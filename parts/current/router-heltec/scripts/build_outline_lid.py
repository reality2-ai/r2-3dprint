#!/usr/bin/env python3
"""Export the optional outline lid using the shared tree profile."""
import json
import hashlib
import subprocess

from build import ROOT, SCAD, inspect


def main():
    output = ROOT / 'stl/router-heltec-lid-outline.stl'
    report_path = ROOT/'test/outline-lid-validation.json'
    def signature():
        h=hashlib.sha256()
        for path in sorted((ROOT/'src').glob('*.scad')):
            h.update(path.name.encode());h.update(path.read_bytes())
        return h.hexdigest()
    source_hash=signature()
    previous=json.loads(report_path.read_text()) if report_path.exists() else {}
    cached=(output.exists() and previous.get('source_sha256')==source_hash
            and previous.get('stl_sha256')==hashlib.sha256(output.read_bytes()).hexdigest())
    if not cached:
        from fast_lids import export
        export(outlined=True,output=output)
        assert signature()==source_hash, 'Source changed during export; rebuild the lid'
    else:
        print('Reusing unchanged outline export; checking mesh again',flush=True)
    outline = inspect(output)
    branded = inspect(ROOT / 'stl/router-heltec-lid.stl')
    assert outline['bounds_mm'] == branded['bounds_mm'], 'Outline lid dimensions differ'
    assert outline['volume_mm3'] > branded['volume_mm3'], 'Check engraving volume'
    report = {'status': 'digital geometry checked; physical fit requires a print trial',
              'parts': {'lid-outline': outline},
              'same_bounds_as_logo_lid': True,
              'added_material_mm3': round(outline['volume_mm3']-branded['volume_mm3'], 2),
              'design': '0.8 mm wide by 0.4 mm deep outline, same screen aperture, blind locating sockets and USB-C relief'}
    report.update(source_sha256=source_hash,stl_sha256=hashlib.sha256(output.read_bytes()).hexdigest())
    (ROOT / 'test/outline-lid-validation.json').write_text(json.dumps(report, indent=2)+'\n')
    print('Outline lid: watertight, one connected solid, matching lid dimensions', flush=True)


if __name__ == '__main__':
    main()
