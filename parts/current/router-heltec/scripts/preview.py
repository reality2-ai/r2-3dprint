"""Build the engineering-viewer router scene from current print meshes and CAD envelopes."""
import ast
from concurrent.futures import ThreadPoolExecutor
import json
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile
import numpy as np
import trimesh as tm
from build import ROOT,SCAD


def main():
    scene=tm.Scene()
    records={}
    def add(name,mesh,colour=None,transform=None):
        if isinstance(mesh,Path):mesh=tm.load(mesh)
        else:mesh=mesh.copy()
        if transform is not None:mesh.apply_transform(transform)
        if colour is not None:
            mesh.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(baseColorFactor=colour,roughnessFactor=.65,metallicFactor=0))
        records[name]={'bounds_mm':mesh.bounds.round(4).tolist(),'triangles':len(mesh.faces)}
        mesh.apply_translation([-70,-72,0])
        mesh.apply_transform(tm.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
        mesh.apply_scale(.001)
        scene.add_geometry(mesh,node_name=name,geom_name=name)
    def shift(x,y,z):return tm.transformations.translation_matrix([x,y,z])
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder)
        source=ROOT/'src/router_heltec_case.scad'
        params=folder/'parameters.scad'
        params.write_text(f'use <{source}>\necho(PREVIEW=[router_closure_spec(),lid_logo_spec()]);\n')
        r=subprocess.run([SCAD,'-o',str(folder/'parameters.csg'),str(params)],capture_output=True,text=True,check=True)
        (offset,seats,guides,screws,base_h,lid_h),logo=ast.literal_eval(re.search(r'PREVIEW = (.+)',r.stderr)[1])
        def envelope(item):
            name,body=item
            path=folder/(name+'.scad');out=folder/(name+'.stl')
            path.write_text(f'use <{source}>\n{body}\n')
            r=subprocess.run([SCAD,'-o',str(out),str(path)],capture_output=True,text=True)
            if r.returncode or 'ERROR:' in r.stderr:raise RuntimeError(r.stdout+r.stderr)
            return name,tm.load(out)
        with ThreadPoolExecutor(max_workers=4) as pool:
            meshes=dict(pool.map(envelope,[('RouterHardware','hardware();'),('RouterCables','cable_envelopes();'),
                                          ('RouterHolders','installed_holders();'),('RouterCovers','installed_covers();')]))
        hardware=meshes.pop('RouterHardware')
        centres=hardware.triangles_center
        colours=np.tile([174,183,188,255],(len(hardware.faces),1))
        pcb=(centres[:,2]>=8.39)&(centres[:,2]<=10.01)&(centres[:,0]>=10)&(centres[:,0]<=95)&(centres[:,1]>=5)&(centres[:,1]<=61)
        colours[pcb]=[41,119,76,255]
        radio=(centres[:,2]>=26.99)&(centres[:,2]<=28.61)&(centres[:,0]>45)&(centres[:,0]<97)&(centres[:,1]>92)&(centres[:,1]<117.5)
        colours[radio]=[44,82,66,255]
        screen=(centres[:,2]>33.9)&(centres[:,0]>48.9)&(centres[:,0]<82.1)&(centres[:,1]>95.3)&(centres[:,1]<114.1)
        colours[screen]=[25,32,38,255]
        lit=screen&(centres[:,0]>54.5)&(centres[:,0]<76.5)&(centres[:,1]>99)&(centres[:,1]<110.4)
        colours[lit]=[64,150,174,255]
        hardware.visual.face_colors=colours
        add('RouterHardware',hardware)
        for name,mesh in meshes.items():add(name,mesh,[75,80,82,255] if name=='RouterCables' else [226,231,231,255])
    stl=ROOT/'stl'
    add('Body_Shell',stl/'router-heltec-base.stl',[245,246,246,255])
    add('Lid',stl/'router-heltec-lid.stl',[245,246,246,255],shift(0,0,base_h))
    add('Lid_Cover',stl/'router-heltec-lid-outline.stl',[245,246,246,255],shift(0,0,base_h))
    add('Tree',stl/'router-heltec-logo-inlay.stl',[9,99,196,255],shift(*logo[2],base_h+lid_h-logo[1]))
    common=stl/'router-heltec-lid-clip.stl'
    assert common.read_bytes()==(ROOT.parent/'sensor/quick-release/clip-test/ribbed.stl').read_bytes()
    clip=tm.load(common).apply_transform(np.array([[1,0,0,0],[0,0,1,-6],[0,-1,0,67.675+offset],[0,0,0,1]]))
    for i,(x,y,a) in enumerate(seats):
        pose=tm.transformations.rotation_matrix(np.deg2rad(a),[0,0,1]);pose[:3,3]=[x,y,0]
        add('Clip'+str(i),clip,[9,99,196,255],pose)
    target=ROOT/'view/MarikoRouter.glb';target.parent.mkdir(exist_ok=True)
    target.write_bytes(scene.export(file_type='glb',include_normals=False))
    assert set(tm.load(target).geometry)==set(records)
    (ROOT/'test/viewer-validation.json').write_text(json.dumps({'parts':records,'shared_sensor_clip':True,'stl_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(stl.glob('*.stl'))},
        'limits':'Printed meshes are current. Components and wiring are illustrative fit envelopes; physical trials remain required.'},indent=2)+'\n')
    print('Engineering router scene:',len(records),'parts,',target.stat().st_size,'bytes',flush=True)

if __name__=='__main__':main()
