#!/usr/bin/env python3
"""Build and check the DFR1195 holder and matching no-window Heltec lid."""
import ast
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
from build import SCAD, inspect, triangles, volume


def render(path, part):
    result = subprocess.run([SCAD, '-o', str(path), '-D', f'part="{part}"',
                             str(ROOT/'src/dfr1195_adapter.scad')],
                            capture_output=True, text=True)
    log = result.stdout + result.stderr
    # Intersections can contain zero-thickness contact faces where a plug
    # meets a PCB edge. Only these known non-manifold export warnings are
    # allowed for probes; their volume is still checked below. Printable
    # meshes and parameter evaluation must be warning-free.
    warnings=[line for line in log.splitlines() if 'WARNING:' in line]
    allowed_contact_warning=part not in ['adapter','lid','parameters'] and all(
        'may not be a valid 2-manifold' in line for line in warnings)
    if 'ERROR:' in log or (warnings and not allowed_contact_warning) or (
            result.returncode and 'Current top level object is empty' not in log):
        raise RuntimeError(log)
    return log


def vertical_hits(faces, x, y):
    """Intersect a vertical ray with exported triangles, not source primitives."""
    hits = []
    for a,b,c in faces:
        den = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-10:
            continue
        u = ((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
        v = ((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
        if min(u,v,1-u-v)>=-1e-7:
            hits.append(u*a[2]+v*b[2]+(1-u-v)*c[2])
    return sorted(set(round(z,4) for z in hits))


def expect_ray(faces, xy, expected):
    found = vertical_hits(faces, *xy)
    assert len(found)==len(expected) and all(abs(a-b)<0.002 for a,b in zip(found,expected)), (xy,found,expected)


def main():
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        log = render(temp/'parameters.csg','parameters')
        line = next(line for line in log.splitlines() if line.startswith('ECHO: adapter_parameters = '))
        values = ast.literal_eval(line.split(' = ',1)[1])
        mount_z,plate,pcb_z,origin,mounts,posts,header_gap,plug,straight,bend,offset,route = values
        assert mounts==[[71.155,122.9],[71.155,86.5]], 'Changed existing base interface'
        assert len(posts)==4 and len(set(map(tuple,posts)))==4
        assert abs(math.dist(posts[0],posts[1])-38)<0.001
        assert abs(math.dist(posts[0],posts[2])-66)<0.001
        assert header_gap>=1 and straight>=40
        # The cable leaves along +X and stays straight for 40 mm from the PCB.
        assert route[0]==[origin[0]+plug,origin[1]+45.8,23]
        assert route[1]==[origin[0]+straight,origin[1]+45.8,23]
        assert route[-1]==[121,52,23], 'Cable must reach the Pi USB-A body'
        jobs=['adapter','lid','fit-interference','board-interference',
              'cable-interference','screw-access','lid-window-void']
        def export(part):
            path=temp/f'{part}.stl'
            render(path,part)
            return part,path
        with ThreadPoolExecutor(max_workers=3) as pool:
            paths=dict(pool.map(export,jobs[:2]))
        report={'status':'digital geometry checked; physical fit requires a print trial',
                'parts':{name:inspect(paths[name]) for name in ['adapter','lid']}}
        print('DFR1195 holder and lid meshes: passed',flush=True)
        with ThreadPoolExecutor(max_workers=3) as pool:
            paths.update(pool.map(export,jobs[2:]))
        for name in jobs[2:]:
            overlap=volume(triangles(paths[name])) if paths[name].exists() else 0
            assert overlap<0.01, f'{name}: {overlap:.6f} mm3 interference'
            report[name+'_mm3']=round(overlap,6)
            print(f'{name}: passed',flush=True)
        faces=triangles(paths['adapter'])
        seat=pcb_z-mount_z
        assert report['parts']['adapter']['bounds_mm']==[[0,46],[0,74],[0,15]]
        for x,y in mounts:
            xy=[x-offset[0],y-offset[1]]
            expect_ray(faces,xy,[])
            # Check inside/outside the 2.8 mm case fastening holes.
            expect_ray(faces,[xy[0]+1.3,xy[1]],[])
            expect_ray(faces,[xy[0]+1.5,xy[1]],[0,plate])
        for x,y in posts:
            xy=[x-offset[0],y-offset[1]]
            expect_ray(faces,xy,[0,seat-7])
            expect_ray(faces,[xy[0]+0.95,xy[1]],[0,seat-7])
            expect_ray(faces,[xy[0]+1.15,xy[1]],[0,seat])
            expect_ray(faces,[xy[0]+2.8,xy[1]],[0,seat])
        lid_faces=triangles(paths['lid'])
        # Full thickness across the former screen opening, including its centre.
        for x in [49,65.5,82]:
            for y in [95.5,104.7,114]:
                expect_ray(lid_faces,[x,y],[0,2.4])
        assert report['parts']['lid']['bounds_mm']==[[0,140],[0,144],[0,3.2]]
        report.update(case_mounts_xy_mm=mounts,board_screw_centres_xy_mm=posts,
                      mounting_pattern_mm=[66,38],pcb_underside_z_mm=pcb_z,
                      header_lid_clearance_mm=header_gap,
                      usb_straight_run_before_bend_mm=straight,
                      modelled_cable_bend_radius_mm=bend,
                      modelled_cable_diameter_mm=4,
                      estimated_plug_body_lwh_mm=[plug,12,8],
                      cable_centreline_length_outside_plugs_mm=round(sum(math.dist(a,b) for a,b in zip(route,route[1:])),1),
                      board_pilot_diameter_depth_mm=[2.1,7],case_clearance_hole_diameter_mm=2.8,
                      screws='Four M2.5 x 6 mm for PCB, two M2.5 x 6 mm for holder',
                      limits=['Manufacturer PCB outline and hole pattern; simplified component envelopes',
                              'User measured about 40 mm from board to cable bend; 20 mm body + 20 mm cable is provisional',
                              '8.5 mm header height, 3 mm underside tails, plug width/height and bend radius need physical fit checks',
                              'Keep the original Heltec base; remove Heltec/GPS holders; use the no-window lid or existing lid with screen blank'])
        for name,filename in [('adapter','router-heltec-dfr1195-holder.stl'),
                              ('lid','router-heltec-lid-no-window.stl')]:
            shutil.copyfile(paths[name],ROOT/'stl'/filename)
        (ROOT/'test/dfr1195-validation.json').write_text(json.dumps(report,indent=2)+'\n')
        print('DFR1195 holder and no-window lid: connected, watertight; fit checks passed',flush=True)


if __name__=='__main__':
    main()
