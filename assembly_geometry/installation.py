"""Ordered bench assembly, from loose components to one named configuration."""
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from itertools import product
import math
from numbers import Real

import cadquery as cq

from .approach import first_touch_offset
from .configuration import Configuration
from .queries import PairRequirement, PairResult, _measure_pair


def _number(value):
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError('Expected a finite real number')
    return float(value)


def _xyz(value):
    xyz = tuple(map(_number, value))
    if len(xyz) != 3:
        raise ValueError('Expected three coordinates')
    return xyz


@dataclass(frozen=True)
class Move:
    """Forward world motion. Rotate around a fixed line, then add translation."""
    shift_mm: tuple
    intervals: int
    turn_deg: float = 0
    axis: tuple | None = None
    pivot_mm: tuple | None = None

    def __post_init__(self):
        object.__setattr__(self, 'shift_mm', _xyz(self.shift_mm))
        object.__setattr__(self, 'turn_deg', _number(self.turn_deg))
        if type(self.intervals) is not int or self.intervals < 2:
            raise ValueError('Check at least one interior pose per move')
        if self.turn_deg:
            if self.axis is None or self.pivot_mm is None:
                raise ValueError('Specify both the world axis and pivot for a turn')
            axis = _xyz(self.axis)
            length = math.hypot(*axis)
            if not 0 < length < math.inf or abs(self.turn_deg) > 90*self.intervals:
                raise ValueError('Use a nonzero axis and at most a quarter turn per interval')
            object.__setattr__(self, 'axis', tuple(x/length for x in axis))
            object.__setattr__(self, 'pivot_mm', _xyz(self.pivot_mm))
        elif self.axis is not None or self.pivot_mm is not None or not any(self.shift_mm):
            raise ValueError('Supply a translation, a turn, or both')

    def transform(self, fraction):
        shift = cq.Location(tuple(x*fraction for x in self.shift_mm))
        if not self.turn_deg:
            return shift
        pivot = cq.Location(self.pivot_mm)
        return shift * pivot * cq.Location((0, 0, 0), self.axis, self.turn_deg*fraction) * pivot.inverse


@dataclass(frozen=True)
class Join:
    """Pick up the whole unit containing moving. Add it to the unit containing onto."""
    moving: str
    onto: str
    moves: tuple[Move, ...]
    requirement: PairRequirement | None = None

    def __post_init__(self):
        moves = tuple(self.moves)
        if not moves or not all(isinstance(m, Move) for m in moves):
            raise ValueError('Supply one or more moves in assembly order')
        object.__setattr__(self, 'moves', moves)


def _clearance(requirement):
    if (not isinstance(requirement, PairRequirement) or requirement.min_overlap_mm3 is not None
            or requirement.max_gap_mm is not None or (requirement.max_overlap_mm3 is None
            and not requirement.min_gap_mm)):
        raise ValueError('Use a maximum overlap or positive minimum gap for insertion. Check seating separately.')
    return requirement


def assembly_steps(configuration, joins, *, requirement):
    """Plan all joins up front. Run any individual step's check() without rendering."""
    if not isinstance(configuration, Configuration) or configuration.kind == 'print':
        raise ValueError('Supply the intended assembled Configuration')
    if not isinstance(joins, Mapping) or not joins:
        raise ValueError('Supply named joins in assembly order')
    _clearance(requirement)
    groups = {name: (name,) for name in configuration.names}
    steps = {}
    for key, join in joins.items():
        if not isinstance(key, str) or not key or not isinstance(join, Join):
            raise TypeError('Expected step names mapped to Join instances')
        for part in (join.moving, join.onto):
            if part not in groups:
                raise KeyError(f'{key}: unknown component {part!r}, available: {tuple(groups)}')
        moving, fixed = groups[join.moving], groups[join.onto]
        if moving == fixed:
            raise ValueError(f'{key}: these parts are already joined')
        steps[key] = Installation(configuration, moving, fixed, join.moves,
                                  _clearance(requirement if join.requirement is None else join.requirement))
        unit = fixed + moving
        for part in unit:
            groups[part] = unit
    units = list(dict.fromkeys(groups.values()))
    if len(units) != 1:
        raise ValueError(f'Assembly leaves separate units: {units}')
    return steps


def _bounds(shapes):
    return cq.Compound.makeCompound(list(shapes)).BoundingBox()


def _apart(a, b):
    # A sufficient test for an approach from free space, not a collision test.
    return any(getattr(left, axis+'max') < getattr(right, axis+'min')
               for left, right in ((a, b), (b, a)) for axis in 'xyz')


def matrix(location):
    transform = location.wrapped.Transformation()
    return tuple(tuple(transform.Value(i, j) for j in (1, 2, 3, 4)) for i in (1, 2, 3))


@dataclass(frozen=True)
class Installation:
    configuration: Configuration
    moving: tuple[str, ...]
    fixed: tuple[str, ...]
    moves: tuple[Move, ...]
    requirement: PairRequirement

    def pose(self, at):
        """One unit of input per leg. Work back from the actual fit, not a second pose table."""
        if not 0 <= at <= len(self.moves):
            raise ValueError('Position outside the installation path')
        end = cq.Location()
        for i in reversed(range(len(self.moves))):
            if at == i+1:
                return end
            move = self.moves[i]
            end = move.transform(1).inverse * end
            if at >= i:
                return move.transform(at-i) * end
        raise ValueError('Invalid path')

    def check(self):
        parts = {k: self.configuration.shape(k) for k in self.moving+self.fixed}
        start = self.pose(0)
        separated = _apart(_bounds(parts[k].moved(start) for k in self.moving),
                           _bounds(parts[k] for k in self.fixed))
        samples = {i + j/m.intervals for i, m in enumerate(self.moves) for j in range(m.intervals)}
        samples.add(float(len(self.moves)))
        probes = []
        # A thin stop can lie entirely between samples. On straight entry
        # try just beyond the first mesh touch, then test the native solids.
        for i, move in enumerate(self.moves):
            if move.turn_deg:
                continue
            destination = self.pose(i+1)
            travel = move.shift_mm
            length = math.hypot(*travel)
            for a, b in product(self.moving, self.fixed):
                offset = first_touch_offset(parts[a].moved(destination), parts[b],
                                            from_side=tuple(-d for d in travel))
                if offset is not None and 1e-9 < offset < length:
                    # An extra diagnostic sample. This advance is neither a fit
                    # allowance nor a bound on the error in the mesh estimate.
                    t = i + 1 - (offset - min(.05, offset/2))/length
                    samples.add(t)
                    probes.append(dict(first=a, second=b, estimated_short_mm=offset, at=t))
        poses = []
        for t in sorted(samples):
            delta = self.pose(t)
            moving = {a: parts[a].moved(delta) for a in self.moving}
            pairs, overlaps = [], []
            for a, b in product(self.moving, self.fixed):
                result, common = _measure_pair(moving[a], parts[b], self.requirement,
                                               first=a, second=b, configuration=self.configuration.name)
                pairs.append(result)
                if result.status == 'failed' and result.overlap_mm3:
                    overlaps.append((a, b, common))
            poses.append(CheckedPose(t, matrix(delta), tuple(pairs), tuple(overlaps)))
        return InstallationResult(self, separated, tuple(probes), tuple(poses))


@dataclass(frozen=True)
class CheckedPose:
    at: float
    delta: tuple
    pairs: tuple[PairResult, ...]
    overlaps: tuple[tuple[str, str, cq.Shape], ...]  # actual common solids for display

    @property
    def status(self):
        return _status(self.pairs)


def _status(results):
    states = {r.status for r in results}
    if 'failed' in states:
        return 'failed'
    return 'passed' if states == {'passed'} else 'inconclusive'


@dataclass(frozen=True)
class InstallationResult:
    step: Installation
    separated_start: bool
    probes: tuple
    poses: tuple[CheckedPose, ...]
    limits: str = ('Only the sampled rigid poses against the receiving unit. '
                   'Other units are set aside. No continuous guarantee, seating, '
                   'hand or tool access, flex, force or print tolerances checked.')

    @property
    def status(self):
        status = _status(self.poses)
        return 'inconclusive' if status == 'passed' and not self.separated_start else status

    @property
    def calculation_completed(self):
        return all(r.calculation_completed for p in self.poses for r in p.pairs)

    def require_passed(self):
        if self.status != 'passed':
            raise AssertionError(self.summary())
        return self

    def summary(self):
        summary = dict(status=self.status, calculation_completed=self.calculation_completed,
                       moving=self.step.moving, fixed=self.step.fixed,
                       separated_start=self.separated_start, samples=len(self.poses),
                       moves=[asdict(m) for m in self.step.moves],
                       requirement={k: v for k, v in asdict(self.step.requirement).items() if v is not None})
        pairs = [(i, p.at, r) for i, p in enumerate(self.poses) for r in p.pairs]
        for status in ('failed', 'inconclusive'):
            for i, at, r in pairs:
                if r.status == status:
                    summary['first_'+status] = dict(sample=i, at=at, first=r.first, second=r.second,
                                                    error=r.error, overlap_mm3=r.overlap_mm3, gap_mm=r.gap_mm)
                    break
        for key, measure, fn in [('maximum_sampled_overlap', 'overlap_mm3', max),
                                 ('minimum_sampled_gap', 'gap_mm', min)]:
            measured = [(i, at, r) for i, at, r in pairs if getattr(r, measure) is not None]
            if measured:
                i, at, r = fn(measured, key=lambda row: getattr(row[2], measure))
                summary[key] = dict(sample=i, at=at, first=r.first, second=r.second,
                                    **{measure: getattr(r, measure)})
        return summary

    def to_dict(self):
        return dict(self.summary(), configuration=self.step.configuration.name, limits=self.limits,
                    probes=self.probes, poses=[dict(at=p.at, delta=p.delta, status=p.status,
                        pairs=[r.to_dict() for r in p.pairs]) for p in self.poses])
