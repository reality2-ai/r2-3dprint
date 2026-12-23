#!/usr/bin/env python3
"""Build the flexible antenna blank and check nominal/oval fit proxies."""
from concurrent.futures import ThreadPoolExecutor
import json
import math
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
                                   str(ROOT/'src/antenna_blank.scad')],capture_output=True,text=True)
            log=result.stdout+result.stderr
            if 'ERROR:' in log or 'WARNING:' in log or (result.returncode and 'Current top level object is empty' not in log):
                raise RuntimeError(log)
            return part,path
        parts=['plug','interference','retention','oval-x','oval-y','coverage']
        with ThreadPoolExecutor(max_workers=3) as pool:
            paths=dict(pool.map(render,parts))
        mesh=inspect(paths['plug'])
        assert mesh['bounds_mm']==[[-6,6],[-6,6],[0,7.6]],mesh
        angles=[]
        for a,b,c in triangles(paths['plug']):
            if min(a[2],b[2],c[2])<0.001:
                continue
            u=[b[i]-a[i] for i in range(3)]
            v=[c[i]-a[i] for i in range(3)]
            n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
            if n[2]<-1e-7:
                angle=math.degrees(math.atan2(math.hypot(n[0],n[1]),-n[2]))
                assert angle>=44.9,angle
                angles.append(angle)
        report={'status':'digital geometry checked; fit in the actual oval print remains a trial',
                'mesh':mesh,'minimum_downward_surface_angle_degrees':round(min(angles),2)}
        for part in parts[1:]:
            faces=triangles(paths[part]) if paths[part].exists() else []
            amount=volume(faces)
            if part=='retention':
                contacts=connected_contact_volumes(faces)
                assert len(contacts)==4 and all(v>0.001 for v in contacts),contacts
                report['four_hook_retention_volumes_mm3']=contacts
            else:
                assert amount<0.01,(part,amount)
            report[part+'_mm3']=round(amount,6)
            print(f'Antenna blank {part}: passed',flush=True)
        report.update(nominal_hole_diameter_mm=6.5,panel_thickness_mm=4,
                      cap_diameter_mm=12,face_thickness_mm=1.6,stem_diameter_mm=6,
                      tip_diameter_mm=4.8,hook_diameter_mm=6.8,slots_mm=1.2,
                      oval_proxy_axes_mm=[7,5.8],quadrant_inward_shift_proxy_mm=0.15,
                      print='PETG; broad outside face flat on bed, fingers upward; no supports',
                      limits=['Actual printed oval dimensions are unknown',
                              'Four quadrant shifts test available space, not spring strain, insertion force or fatigue',
                              'Cap covers the hole; no weatherproof seal is claimed'])
        shutil.copyfile(paths['plug'],ROOT/'stl/router-heltec-wifi-antenna-blank.stl')
        (ROOT/'test/antenna-blank-validation.json').write_text(json.dumps(report,indent=2)+'\n')
        print('Antenna blank: connected, watertight; four hooks and oval fit proxies passed',flush=True)


if __name__=='__main__':
    main()
