"""Look through the pins, entrance, and the short belly and lip bridges."""
import json
from pathlib import Path
from cad_inspection.sliced import slice_section

planes = {
    'pivots': ('body', (23.3,-4.5), (23.3,4.5), (14,21)),
    'eye': ('tail', (-8,1.4), (7,1.4), (0,10.8)),
    'trial-pivots': ('trial', (-15.7,-4.5), (-15.7,4.5), (14,21)),
    'trial-eye': ('trial', (-8,1.4), (7,1.4), (0,10.8)),
    'belly': ('body', (-20,-.94),(-4,-.94),(8.2,15.2)),
    'nose': ('body',(-49,.2),(-34,.2),(16,28)),
}


def plots(dest):
    for name, (part, start, end, levels) in planes.items():
        report = Path('.execution')/f'look-{part}.json'
        run = json.loads(report.read_text())['slice']['kept_run_directory']
        svg, data = slice_section(run, start_mm=start, end_mm=end, z_mm=levels)
        (dest/f'{name}.svg').write_bytes(svg)
        if 'pivots' in name:
            print(name, data['bed_translation_mm'])
            for row in data['bands']:
                if 17.6 < row['z_mm'][1] < 17.95:
                    print(row)
        if 'eye' in name:
            print(name, data['bed_translation_mm'])
            for row in data['bands']:
                if 8.5 < row['z_mm'][1] < 8.75:
                    print(row)


if __name__ == '__main__':
    plots(Path('model/squirrel_lookout/renders/paths'))
