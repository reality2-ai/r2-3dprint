"""Visual kinematic study in mm. No STL or fabrication exports."""
import math, os, subprocess, tempfile, sys, base64
from pathlib import Path
import numpy as np
import trimesh as tm
from manifold3d import CrossSection as CS
here=Path(__file__).resolve().parent
sensor=here.parents[2]/'current'/'sensor'
def spin(mesh,degrees,axis,origin=(0,0,0)):
    return mesh.copy().apply_transform(tm.transformations.rotation_matrix(math.radians(degrees),np.eye(3)[axis],origin))
def bar(x,z,w,h):
    return CS.square((w,h)).translate((x,z))
def disc(x,z,r):
    return CS.circle(r,48).translate((x,z))
def poly(points):
    return CS.hull_points(np.array(points,float))
def beam(a,b,r):
    return (disc(*a,r)+disc(*b,r)).hull()
def plate(shape,y,w):
    m=shape.extrude(w).to_mesh()
    return spin(tm.Trimesh(m.vert_properties[:,:3],m.tri_verts),90,0).apply_translation([0,y+w/2,0])
def export(tmp):
    def read(name):return tm.load_mesh(tmp/(name+'.stl'))
    shell=tm.boolean.difference([read('B16-blank'),read('front-mark'),read('leaf-relief')])
    lid=spin(tm.boolean.difference([read('plain'),read('mark')]),180,0).apply_translation([0,0,73])
    assert shell.is_volume and lid.is_volume
    # Fixed pivot, lid saddle, and eccentric (14 degrees past dead centre).
    a=(69,43); b=(69,68); r=7.5
    def crank(t):return (a[0]+r*math.sin(math.radians(t)),a[1]-r*math.cos(math.radians(t)))
    c=crank(-14)
    hinge=(-71,62)
    groups={key:[] for key in ['Shell','Cap','Handle','Link','Axle','Sleeve','Knuckle','Jaw','Keeper','Crown','Stud','Grip']}
    def add(key,shape,y,w):groups[key].append(plate(shape,y,w))
    for s in [-1,1]:
        y=s*51
        # The saddle is outside the drip skirt. Both arms straddle it.
        saddle=poly([(62.1,64.3),(68.2,62.4),(72.8,63.6),(73.3,69.5),(62.1,69.5)])
        saddle-=disc(*b,2.32)+bar(66.68,68,4.64,5)
        add('Keeper',saddle,y,16)
        foot=(bar(52.9,35.5,2,16)+disc(*a,4.3)).hull()-disc(*a,2.5)
        add('Sleeve',foot,y,10.2)
        add('Axle',disc(*a,2.25),y,19)
        # Lever and twin draw arms lie in separate parallel planes.
        lever=(beam(a,c,4.45)+beam(c,(69,15),3.2))-disc(*a,2.5)-disc(*c,2.05)
        for side in (-1,1):
            add('Handle',lever,y+side*7.35,3.6)
            add('Axle',disc(*a,3.1),y+side*9.55,.72)
            add('Link',beam(c,b,3.85)-disc(*c,2.05)-disc(*b,2.05),y+side*12.1,3.6)
            for centre,group in [(c,'Stud'),(b,'Crown')]:
                add(group,disc(*centre,2.7),y+side*14.55,1.05)
        add('Handle',beam((69.8,14.8),(68.9,26),3.25),y,18)
        for z in [13.7,16.5,19.3,22.1]:
            add('Grip',disc(73.1-.08*(z-14),.0+z,.62),y,14)
        add('Stud',disc(*c,1.85),y,29)
        add('Crown',disc(*b,1.9),y,29)
        # Two rear C-hooks open towards the bridge and lift away forwards
        # once the skirt is clear. No pivot passes through the sealed wall.
        y=s*61
        for side in (-1,1):
            ear=(bar(-54.9,53,2,9)+disc(*hinge,3.95)).hull()-disc(*hinge,2.48)-bar(-64.5,63.15,15,5)
            add('Knuckle',ear,y+side*8.6,3.6)
        add('Axle',disc(*hinge,2.25),y,22)
        hook=(bar(-63.4,64.7,1.5,6.4)+disc(*hinge,5.6)).hull()
        hook-=disc(*hinge,2.58)+bar(-79,59.42,8,5.16)
        add('Jaw',hook,y,12.6)
    # Union the case and lid features, retaining separate preview colours
    # for pin and handle assemblies.
    def union(key,*extra):return tm.boolean.union([*groups[key],*extra])
    groups['Shell']=[union('Sleeve',shell,*groups['Knuckle'])]
    groups['Cap']=[union('Keeper',lid,*groups['Jaw'])]
    for key in ['Sleeve','Knuckle','Keeper','Jaw']:del groups[key]
    groups['Handle']=[union('Handle',*groups.pop('Grip'))]
    scene=tm.Scene()
    models={}
    for name,parts in groups.items():
        m=tm.util.concatenate(parts)
        print(name,m.body_count,m.is_volume,flush=True)
        assert m.is_volume
        models[name]=m
        scene.add_geometry(spin(m,-90,0).apply_scale(.001),node_name=name,geom_name=name)
    scene.export(tmp/'latch.glb',include_normals=False)
    return models
def pack(tmp,output):
    deps=Path(os.environ.get('NODE_PATH',sensor/'scripts/preview/node_modules'))
    js=subprocess.check_output([deps/'.bin/esbuild',here/'viewer.js','--bundle','--minify','--legal-comments=inline'],
        env=dict(os.environ,NODE_PATH=str(deps)),text=True)
    html=(here/'page.html').read_text()
    for k,path in [('CAD',here.parent/'integral/Integral-B16.glb'),('LATCH',tmp/'latch.glb')]:
        html=html.replace('__'+k+'__',base64.b64encode(path.read_bytes()).decode())
    output.write_text(html.replace('__JS__','/*'+(deps/'three/LICENSE').read_text()+'*/\n'+js.replace('</script','<\\/script')))
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder:
        tmp=Path(folder)
        for key in ('B16-blank','plain','mark','front-mark','leaf-relief'):
            subprocess.run([os.environ.get('OPENSCAD','openscad'),'-D','asa_webs=true','-D','tongue_gap=1.15','--hardwarnings',
                '-D',f'model="{key}"','--export-format','binstl','-o',tmp/(key+'.stl'),here/'envelope.scad'],check=True)
        subprocess.run([sys.executable,sensor/'integral/clean.py',tmp/'B16-blank'],check=True)
        export(tmp)
        pack(tmp,Path(sys.argv[1]))
