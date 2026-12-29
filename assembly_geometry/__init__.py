"""Optional native-assembly snapshots and explicit geometric intent. See README.md."""
from .configuration import Configuration, Resolution, solve, rigid_location, constrain
from .approach import BallContact, ContactSurface, first_touch_offset
from .queries import PairRequirement, PairResult, MotionResult, check_pair, sample_motion
from .installation import Join, Move, InstallationResult, assembly_steps

__all__ = ['Configuration', 'Resolution', 'solve', 'PairRequirement', 'PairResult',
           'MotionResult', 'check_pair', 'sample_motion', 'rigid_location', 'constrain',
           'Join', 'Move', 'InstallationResult', 'assembly_steps', 'first_touch_offset', 'ContactSurface', 'BallContact']
