"""Export the closure trial and check its actual meshes. Needs trimesh + manifold3d."""
import argparse
import ast
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import shutil
import numpy as np
import trimesh

FOLDER=Path(__file__).resolve().parent
ROOT=FOLDER.parents[2]
sys.path.insert(0,str(ROOT/'parts/current/router-heltec/scripts'))
from build import inspect
from check_lids import expect_ray
from build import triangles
SCAD=os.environ.get('OPENSCAD','openscad')

def render(part,path):
    source=FOLDER/('coupon.scad' if part.endswith('-coupon') else 'closure.scad')
    r=subprocess.run([SCAD,'-o',str(path),'-D',f'part="{part}"',str(source)],capture_output=True,text=True)
    if r.returncode or 'ERROR:' in r.stderr:raise RuntimeError(r.stdout+r.stderr)

def overlap(a,b):
    return max(0,float(trimesh.boolean.intersection([a,b],engine='manifold').volume))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only',action='store_true')
    args=parser.parse_args()
    report={'status':'digital geometry checks; physical fit, strength and fatigue unverified','parts':{}}
    for part in ('base','lid','clip','base-coupon','lid-coupon'):
        path=FOLDER/'stl'/f'{part}.stl'
        if not args.check_only:
            if part=="clip":shutil.copyfile(ROOT/"parts/current/sensor/quick-release/clip-test/ribbed.stl",path)
            else:render(part,path)
        report['parts'][part]=inspect(path)
        print(part,report['parts'][part],flush=True)
    with tempfile.TemporaryDirectory() as temp:
        output=Path(temp)/'parameters.csg'
        r=subprocess.run([SCAD,'-o',str(output),'-D','part="parameters"',str(FOLDER/'closure.scad')],capture_output=True,text=True,check=True)
        offset,seats,guides,screws,base_h,lid_h=ast.literal_eval(re.search(r'CLOSURE = (.+)',r.stderr)[1])
    base=trimesh.load(FOLDER/'stl/base.stl')
    lid=trimesh.load(FOLDER/'stl/lid.stl').apply_translation([0,0,32])
    clip=trimesh.load(FOLDER/'stl/clip.stl').apply_transform(
        np.array([[1,0,0,0],[0,0,1,-6],[0,-1,0,67.675+offset],[0,0,0,1]]))
    assert (FOLDER/'stl/clip.stl').read_bytes()==(ROOT/'parts/current/sensor/quick-release/clip-test/ribbed.stl').read_bytes(), 'Use the exact shared sensor clip file'
    report['base_lid_overlap_mm3']=overlap(base,lid)
    assert report['base_lid_overlap_mm3']<.001
    clips=[]
    report['clips']=[]
    for x,y,angle in seats:
        t=trimesh.transformations.rotation_matrix(np.deg2rad(angle),[0,0,1])
        t[:3,3]=[x,y,0]
        fitted=clip.copy().apply_transform(t)
        clips.append(fitted)
        outward=t[:3,0]*.5
        result={'centre':[x,y],
                'seated_overlap_mm3':overlap(fitted,base)+overlap(fitted,lid),
                'lid_lift_0_3_mm_engagement_mm3':overlap(fitted,lid.copy().apply_translation([0,0,.3])),
                'outward_pull_0_5_mm_engagement_mm3':overlap(fitted.copy().apply_translation(outward),base)}
        assert result['seated_overlap_mm3']<.001,result
        assert result['lid_lift_0_3_mm_engagement_mm3']>.001,result
        assert result['outward_pull_0_5_mm_engagement_mm3']>.001,result
        report['clips'].append(result)
        print('clip',result,flush=True)
    power_path=trimesh.creation.box([14,42.4,9]).apply_translation([20.6,-18.8,11.9])
    report['power_opening_insertion_overlap_mm3']=sum(overlap(m,power_path) for m in [base,lid,*clips])
    assert report['power_opening_insertion_overlap_mm3']<.001
    # All top bores must be closed; four blind sockets retain 1.55 mm roof.
    faces=triangles(FOLDER/'stl/lid.stl')
    for p in screws:
        expect_ray(faces,p,[1.25,2.8] if p in guides else [0,2.8])
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/'hardware.stl'
        render('envelopes',path)
        hardware=trimesh.load(path)
        report['hardware_overlap_mm3']=sum(overlap(m,hardware) for m in [base,lid,*clips])
        assert report['hardware_overlap_mm3']<.001,report['hardware_overlap_mm3']
    (FOLDER/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print('All mesh clearance and individual clip retention checks passed.',flush=True)

if __name__=='__main__':main()
