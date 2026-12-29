"""Fresh complete-geometry checks paired with display-only inspections."""
from dataclasses import dataclass, replace
from functools import partial

import cadquery as cq
from assembly_geometry import Configuration, Join, assembly_steps, sample_motion
from .spec import Inspection, Arrow, Camera, View, safe_name


@dataclass(frozen=True)
class CheckedInspection:
    inspection: Inspection
    answer: object  # native result, usable by engineering_evidence()
    selected_sample: float | None = None
    caption: str = ''  # purpose without a snapshot-specific verdict during playback
    guide: dict | None = None


@dataclass(frozen=True)
class AssemblyStep:
    join: Join
    view: View
    title: str
    instruction: str
    cues: tuple[str, ...] = ()  # Optional short caption for each successive Move.
    fade: str | None = None  # Temporarily see through 'fixed' or 'moving' material.
    fit_note: str = ''  # Physical implication shown with the failing measurement.
    # A pin can be threaded with one head, then upset in place. Check both
    # shapes. Do not pretend the second head passed through the bore.
    as_inserted: Configuration | None = None
    forming: str = ''


def assembly_inspections(configuration, steps, *, title, assumptions, requirement, trial_of=None,
                         overview='', finish_camera=None, finish_note=''):
    """Make lazy recipes. A separate single-join trial can compare a rejected approach."""
    plan = assembly_steps(configuration, {k: v.join for k, v in steps.items()}, requirement=requirement)
    if trial_of is not None and trial_of not in steps:
        raise ValueError('Select a named join to try in isolation')
    if finish_camera is not None and not isinstance(finish_camera, Camera):
        raise ValueError('Use a Camera for the final view')
    if not isinstance(overview, str) or not isinstance(finish_note, str):
        raise ValueError('Supply text for the opening and final captions')
    recipes = {}
    for key, step in steps.items():
        safe_name(key)
        if not all(isinstance(s, str) and s.strip()
                   for s in (title, assumptions, step.title, step.instruction)):
            raise ValueError('Name the assembly and step, give instructions and state physical assumptions')
        view = step.view
        if view.components or view.section or view.annotations:
            raise ValueError('Use the complete units. Put sections or annotations in a separate inspection.')
        if any(k not in configuration.names for k, _ in view.colors):
            raise ValueError('Unknown assembly colour component')
        stage = plan[key]
        if step.as_inserted is not None or step.forming:
            if (not isinstance(step.as_inserted, Configuration) or step.as_inserted.kind == 'print'
                    or not isinstance(step.forming, str) or not step.forming.strip()
                    or len(stage.moving) != 1 or key == next(reversed(plan))):
                raise ValueError('Form one loose part in place before a later step. Supply its entry configuration and instructions.')
            if not set(stage.moving + stage.fixed).issubset(step.as_inserted.names):
                raise ValueError('The entry configuration must include the same moving and receiving parts')
        parts = stage.fixed + stage.moving
        view = replace(view, components=parts, colors=tuple(c for c in view.colors if c[0] in parts))
        if not isinstance(step.cues, tuple) or (step.cues and (
                len(step.cues) != len(step.join.moves) or
                not all(isinstance(s, str) and s.strip() for s in step.cues))):
            raise ValueError('Give one short cue per move or leave cues empty')
        if not isinstance(step.fit_note, str):
            raise ValueError('Supply text for the fit note')
        if step.fade not in (None, 'fixed', 'moving'):
            raise ValueError('Fade only the fixed or moving unit')
        guide = dict(title=title, overview=overview, assumptions=assumptions, steps=list(steps), trial_of=trial_of,
                     cues=step.cues, fade=step.fade, fit_note=step.fit_note)
        if key == next(reversed(plan)):
            guide['finish_note'] = finish_note
            if finish_camera is not None:
                guide['finish_axes'] = [v.toTuple() for v in finish_camera.axes]
        if trial_of is None or trial_of == key:
            name = key if trial_of is None else key+'-trial'
            recipes[name] = partial(_assembly_inspection, stage, view, step.title, step.instruction, guide,
                                    step.as_inserted, step.forming)
    return recipes


def _assembly_inspection(stage, view, title, instruction, guide, as_inserted, forming):
    if as_inserted is not None:
        from .render import shape_digest, subject_parts
        ready = stage.configuration
        key, = stage.moving
        fitted, _, _ = subject_parts(ready)
        stock, _, _ = subject_parts(as_inserted)
        if any(shape_digest(fitted[k]) != shape_digest(stock[k]) for k in stage.fixed):
            raise ValueError('The receiving parts must stay fixed during forming')
        # Record the final envelope separately. A failed or unresolved final
        # fit cannot qualify a walkthrough, even if insertion was clear.
        fit = [ready.check(key, other, stage.requirement).to_dict() for other in stage.fixed]
        guide = dict(guide, forming=forming, formed_fit=fit, formed_digest=shape_digest(fitted[key]))
        stage = replace(stage, configuration=as_inserted)
        instruction += ' ' + forming
    answer = stage.check()
    purpose = f'{instruction} Target pose. Sampled rigid path {answer.status}.'
    return CheckedInspection(Inspection(stage.configuration, view, purpose, title),
                             answer, caption=instruction, guide=guide)


def pair_inspection(configuration, first, second, requirement, *, view, purpose,
                    title='', question_ids=()):
    """Check current full parts, then annotate distance witnesses when available."""
    caption = purpose
    answer = configuration.check(first, second, requirement)
    annotations = list(view.annotations)
    if answer.closest_points_mm is not None:
        a, b = answer.closest_points_mm
        annotations += [Arrow(a, b, f'unsigned gap {answer.gap_mm:g} mm')]
    if answer.error:
        purpose += f' Calculation inconclusive: {answer.error}'
    purpose += f' Pair check: {answer.status}.'
    return CheckedInspection(Inspection(configuration, replace(view, annotations=tuple(annotations)),
                                        purpose, title, question_ids), answer, caption=caption)


def motion_inspection(configuration, moving, obstacle, requirement, *, samples,
                      transform, parameter, units, select, view, purpose,
                      title='', question_ids=()):
    """Compute current sampled path once; render an exact recorded pose.

    select is a supplied sample value or 'first_unsuccessful'. The latter raises
    if all samples pass: callers must explicitly choose a successful overview.
    Other components retain their snapshot positions. No stale result replay.
    """
    answer = sample_motion(configuration, moving, obstacle, requirement, samples=samples,
                           transform=transform, parameter=parameter, units=units)
    if select == 'first_unsuccessful':
        index = next((i for i, r in enumerate(answer.results) if r.status != 'passed'), None)
        if index is None:
            raise ValueError('No unsuccessful sampled pose; select an explicit sample')
    else:
        if select not in answer.samples:
            raise ValueError('Selected pose must be one of the checked samples')
        index = answer.samples.index(select)
    # Poses retain absolute native placement. Recover delta without rerunning
    # an arbitrary transform callback (which might have construction side effects).
    delta = cq.Location(*answer.poses[index])*configuration.location(moving).inverse
    # Keep hierarchy/path identity by using a copied native assembly and replacing
    # only its moving node's world pose, instead of exposing flattened aliases.
    assembly = configuration.assembly()
    node = assembly.objects[assembly.name+'/'+moving] if assembly.name+'/'+moving in assembly.objects else assembly.objects[moving]
    parent_world = configuration.location(moving)*node.loc.inverse
    original_location = node.loc
    node.loc = parent_world.inverse*delta*parent_world*original_location
    # sample_motion moves this node's geometry, not a whole subtree. Compensate
    # its immediate children so every other component keeps its checked pose.
    compensation = node.loc.inverse*original_location
    for child in node.children:
        child.loc = compensation*child.loc
    # A solved snapshot has authoritative positions, but its copied constraints
    # describe the source pose. Prescribed motion does not re-solve/enforce them.
    # Clear declarations only on the display copy before adopting explicit poses.
    for _, member in assembly.traverse():
        member.constraints = []
    pose = Configuration.explicit(assembly, name=f'{configuration.name}:{parameter}={answer.samples[index]}',
                                  kind='intermediate', parameters={**configuration.parameters, parameter: answer.samples[index]})
    pair = answer.results[index]
    annotations = list(view.annotations)
    if pair.closest_points_mm is not None:
        a, b = pair.closest_points_mm
        annotations.append(Arrow(a, b, f'unsigned gap {pair.gap_mm:g} mm'))
    caption = purpose
    purpose += f' {parameter}={answer.samples[index]:g} {units}. Sample {pair.status}. Path {answer.status}. Sampled poses only.'
    return CheckedInspection(Inspection(pose, replace(view, annotations=tuple(annotations)), purpose,
                                        title, question_ids), answer, answer.samples[index], caption)
