"""Build a self-contained, local review of the solar mount and its sections."""
from pathlib import Path
import base64, os, subprocess
from check import RISE, panel_fit, panel_transform, fittings
from antenna_clip import fitted, section
from service_check import parked_lead
from check import HERE, PARENT, parts, tm, b, v, rot, np, p105

def bundle():
    p=parts('B16',legacy=True)
    scene=tm.Scene()
    def add(key,mesh):
        assert mesh.is_volume and mesh.volume>0
        scene.add_geometry(rot(mesh,-90,0).apply_scale(.001),node_name=key,geom_name=key)
    add('Brace',fitted())
    for i,m in enumerate(fittings('B16')):
        if i<4:add('Radio'+str(i),m)
    for name,mesh,_ in section('B16',p['Shoe0']):
        if name!='Brace':add('Antenna'+name,mesh)
    add('Tree',v.seated(v.load('front-inlay'),flush=True))
    for name,m in p.items():
        if name.startswith(('Shoe','Case','Carrier','Key','Clip','Lid')):
            add(name,m)
        elif name.startswith(('Riser','Keeper','Frame','Rail','Seal')):
            add('Service'+name,m)
    for label,mesh,_ in p105.display_parts():
        if label in ('Board','Skin','Junction','Cells'):
            add('Service'+label,panel_fit(mesh,25))
    add('ServiceLead',parked_lead(25,0))
    for view,box,names in [
        ('Foot',b.box([6,26,45],[35,88,42]), ['Case','Shoe0']),
        ('Ridge',b.box([12,27,24],[1,88,86+RISE]), ['Shoe0','Carrier']),
        ('Lock',b.box([24,14,28],[22,77.75,88+RISE]), ['Key01','Shoe0','Carrier'])]:
        for name in names:
            add(view+name,tm.boolean.intersection([p[name],box]))
    # The first two cuts expose the +X face, the last exposes +Y.
    # Section the tilted assembly in panel coordinates, exposing the
    # centre of one keeper from the side and the rail spring from above.
    inv=np.linalg.inv(panel_transform(25,0))
    for view,box,names in [
        ('Catch',b.box([59,6,46],[-72,73.5,9]), ['Frame','Riser0','Keeper0','Rail0']),
        ('Tongue',b.box([94,20,3],[42,83,10.05]), ['Rail0','Frame'])]:
        for name in names:
            mesh=p[name].copy().apply_transform(inv)
            add(view+name,tm.boolean.intersection([mesh,box]))
    deps=Path(os.environ.get('NODE_PATH',PARENT/'scripts/preview/node_modules'))
    js=subprocess.check_output([deps/'.bin/esbuild',HERE/'viewer.js','--bundle','--minify','--legal-comments=inline'],
        env=dict(os.environ,NODE_PATH=str(deps)),text=True)
    # The bundled Three.js shaders include trailing spaces and tabs.
    js="\n".join(line.rstrip(" \t") for line in js.split("\n"))
    data=base64.b64encode(scene.export(file_type='glb',include_normals=False)).decode()
    html=(HERE/'page.html').read_text().replace('__CAD__',data).replace('__JS__',js.replace('</script','<\\/script'))
    (HERE/'Keyed.html').write_text(html.replace('__LICENSE__',(deps/'three/LICENSE').read_text()))

if __name__=='__main__':bundle()
