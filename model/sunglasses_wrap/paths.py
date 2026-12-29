"""Regenerate the wrap's sections from the four retained evaluator reports."""
import json
from pathlib import Path
import sys
from model.sunglasses_slide.paths import artwork, read_run

HERE = Path(__file__).resolve().parent


def profile(path):
    root, name = read_run(path, HERE)
    probe = json.loads(Path(path).read_text())['slice']
    assert not probe['support_probe']['generated'] and not probe['log_notices']
    settings = json.loads((root/'effective-settings.json').read_text())
    if name in ('button_trial', 'sunglasses_wrap'):
        assert settings['wall_generator']=='arachne' and settings['wall_loops']=='4'
        if name == 'button_trial':
            artwork(root, HERE, [('button', (0., -50.), (0., -39.), (16., 32.)),
                                 ('socket', (0., 38.), (0., 50.), (36., 58.))])
        else:
            artwork(root, HERE, [('shield', (0., 65.), (0., 79.), (0., 5.))])
    elif name in ('wrap_lining', 'loop_trial'):
        assert settings['wall_generator']=='classic' and settings['ironing_flow']=='50%'
        assert settings['filament_max_volumetric_speed']==['9']
        if name == 'loop_trial':
            artwork(root, HERE, [('pull', (0., -171.), (0., -151.), (0., 13.)),
                                 ('loop', (5., -146.), (13., -146.), (0., 2.)),
                                 ('key', (0., -15.), (0., -1.), (0., 5.))])
        else:
            artwork(root, HERE, [('rear-band', (0., -38.), (0., -12.), (0., 3.)),
                                 ('front-band', (0., -118.), (0., -91.), (0., 3.)),
                                 ('rib', (0., -44.), (0., -32.), (0., 5.)),
                                 ('floor', (0., 46.), (0., 58.), (0., 2.4)),
                                 ('wall', (0., 8.), (0., 13.), (8., 16.))])
    else:
        raise ValueError(name)


if __name__ == '__main__':
    for file in sys.argv[1:]:
        profile(file)
