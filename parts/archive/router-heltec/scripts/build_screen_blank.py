#!/usr/bin/env python3
"""Export the screen blank, check all four springs and both retaining hooks."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1]/'current/router-heltec/scripts'))
from build import SCAD, inspect, triangles, volume, connected_contact_volumes


def main():
    with tempfile.TemporaryDirectory() as temp:
        def render(part):
            path=Path(temp)/f'{part}.stl'
            result=subprocess.run([SCAD,'-o',str(path),'-D',f'part="{part}"',
                                   str(ROOT/'src/screen_blank.scad')],capture_output=True,text=True)
            log=result.stdout+result.stderr
            if 'ERROR:' in log or 'WARNING:' in log or (result.returncode and 'Current top level object is empty' not in log):
                raise RuntimeError(log)
            return part,path
        parts=['cover','interference','contact','retention-left','retention-right','coverage']
        with ThreadPoolExecutor(max_workers=3) as pool:
            paths=dict(pool.map(render,parts))
        mesh=inspect(paths['cover'])
        assert mesh['bounds_mm']==[[-18,18],[-10.8,10.8],[0,6]],mesh
        report={'status':'digital geometry checked; PETG clip fit needs a print trial','mesh':mesh}
        for part in parts[1:]:
            faces=triangles(paths[part]) if paths[part].exists() else []
            amount=volume(faces)
            if part in ['interference','coverage']:
                assert amount<0.01, (part,amount)
            else:
                assert amount>0.001, (part,amount)
            if part=='contact':
                contacts=connected_contact_volumes(faces)
                assert len(contacts)==4 and all(v>0.001 for v in contacts),contacts
                report['four_spring_contact_volumes_mm3']=contacts
            report[part+'_mm3']=round(amount,6)
            print(f'Screen blank {part}: passed',flush=True)
        report.update(aperture_mm=[33.6,19.2],lid_thickness_mm=2.4,
                      face_thickness_mm=1.2,flange_per_side_mm=1.2,
                      clip_depth_below_lid_top_mm=4.8,
                      print='Outer face on bed, spring fingers upward; PETG, same profile as side covers',
                      limits=['Relaxed spring contact is masked only at four wall faces',
                              'Both hooks checked beyond preload at 0.6 mm pull; holding force is unmeasured',
                              'Clearance uses the DFR1195 conversion component/cable envelopes'])
        shutil.copyfile(paths['cover'],ROOT/'stl/router-heltec-screen-blank.stl')
        (ROOT/'test/screen-blank-validation.json').write_text(json.dumps(report,indent=2)+'\n')
        print('Screen blank: connected, watertight; lid and DFR1195 fit checks passed',flush=True)


if __name__=='__main__':
    main()
