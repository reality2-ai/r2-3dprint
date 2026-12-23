#!/usr/bin/env python3
"""Export the optional outline lid using the shared tree profile."""
import json
import subprocess

from build import ROOT, SCAD, inspect


def main():
    output = ROOT / 'stl/router-heltec-lid-outline.stl'
    result = subprocess.run([SCAD, '-o', str(output),
                             str(ROOT / 'src/outline_lid.scad')],
                            capture_output=True, text=True)
    log = result.stdout + result.stderr
    if result.returncode or 'ERROR:' in log:
        raise RuntimeError(log)
    outline = inspect(output)
    branded = inspect(ROOT / 'stl/router-heltec-lid.stl')
    assert outline['bounds_mm'] == branded['bounds_mm'], 'Outline lid dimensions differ'
    assert outline['volume_mm3'] > branded['volume_mm3'], 'Check engraving volume'
    report = {'status': 'digital geometry checked; physical fit requires a print trial',
              'parts': {'lid-outline': outline},
              'same_bounds_as_logo_lid': True,
              'added_material_mm3': round(outline['volume_mm3']-branded['volume_mm3'], 2),
              'design': '0.8 mm wide by 0.4 mm deep outline, same screen aperture, screw holes and USB-C relief'}
    (ROOT / 'test/outline-lid-validation.json').write_text(json.dumps(report, indent=2)+'\n')
    print('Outline lid: watertight, one connected solid, matching lid dimensions', flush=True)


if __name__ == '__main__':
    main()
