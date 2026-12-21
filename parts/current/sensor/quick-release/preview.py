"""Bundle both fitted models and a local viewer using the existing preview dependencies."""
from pathlib import Path
import base64, os, subprocess, tempfile, json
from verify import ARCHIVE, HOME, SCRIPTS, b, c, p105, r16, build, move, rot, tm, np
import pod


def model(name):
    fixed, fast=build(name)
    scene=tm.Scene()
    def add(label,m,colour):
        m=rot(m,-90,0).apply_scale(.001)
        m.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(
            name=colour,baseColorFactor=list(bytes.fromhex(colour))+[255],roughnessFactor=.63,metallicFactor=0.))
        scene.add_geometry(m,geom_name=label,node_name=label)
    for key,m in fixed.items():
        col={'Case':'216664','Lid':'f2efe6','PCB':'225c80','Frame':'488a89','Carrier':'426970'}
        add(key,m,col.get(key,'b6c5cb' if key.startswith('BoardScrew') else '254752'))
    for key,m in fast.items():
        add(key,m,'f98228' if key.startswith('Clasp') else 'ffc449')
    for label,m,col in p105.display_parts():
        if label in ('Board','Skin','Cells','Junction'): add('PV'+label,p105.fit(m,25),col)
    add('PVCable',p105.cable(25,0,c.SOLAR),'db6d30')
    add('Seal',move(tm.load_mesh(b.STL/'shared/gasket-closed.stl'),0,0,66.6),'b2522c')
    for key,m,col in c.hardware(): add('Radar'+key,m,col)
    for key,m,col in c.gland_parts(): add('Gland'+key,c.advance(m,*c.SOLAR),col)
    for key,m,col in pod.ports(): add('Port'+key,m,col)
    if name=='B16':
        for key,m,col in pod.connector((0,0,0),'MainPort'):
            if not key.startswith('Jumper'): add('Port'+key,move(rot(m,-90,0),*pod.MAIN),col)
    for radio in (['LoRa'] if name=='B14' else ['LoRa','WiFi']):
        for i,m in enumerate(b.antenna(radio,2.4)):
            add('Radio'+radio+str(i),c.radio_port(m,radio),'303b41' if i else 'c59442')
    data=json.loads((SCRIPTS/'preview/b14.json').read_text()) if name=='B14' else r16.DATA
    for label,m,col in r16.components(data,b14=name=='B14'):
        add('PCB'+label,m,col)
    # Cell count, holder orientation and pad match the main assembly preview.
    cells,x,y,pad=(2,-6.7,-26.7,2) if name=='B14' else (3,0,-17.2,.8)
    width=20*cells+1.5
    for k in ('base','frame'):
        m=tm.load_mesh(b.ROOT.parent/f'battery-holder/stl/battery-{cells}-protected-two-part-{k}.stl')
        if k=='frame': m=move(rot(m,180,0),0,width,20.7)
        add('Battery'+k,move(rot(m,90),x+width/2,y-30,42.3+pad),'dcaf64')
    for i in range(cells):
        add('Cell'+str(i),move(rot(b.cylinder(18.5,-34.5,34.5),90,0),20*i-10*(cells-1)+x,y,42.3+pad+12.45),'118194')
    joint=None
    if name=='B16':
        # Show the actual mid-side clip and surrounding rim in cross section.
        assembly=scene
        scene=tm.Scene()
        cutter=b.box([28,10,24],[56,5,66])
        seal=move(tm.load_mesh(b.STL/'shared/gasket-closed.stl'),0,0,66.6)
        for key,part,col in [('Shell',fixed['Case'],'216664'),('Lid',fixed['Lid'],'f2efe6'),
                             ('Gasket',seal,'b62c48'),('Clip',fast['Clasp01'],'f98228')]:
            add(key,tm.boolean.intersection([part,cutter]),col)
        joint=base64.b64encode(scene.export(file_type='glb',include_normals=False)).decode()
        scene=assembly
    glb=scene.export(file_type='glb',include_normals=False)
    assert len(tm.load_scene(__import__('io').BytesIO(glb),file_type='glb').geometry)==len(scene.geometry)
    (ARCHIVE/f'Quick-{name}.glb').write_bytes(glb)
    return base64.b64encode(glb).decode(), joint


if __name__=='__main__':
    deps=Path(os.environ.get('NODE_PATH', SCRIPTS/'preview/node_modules'))
    page=(HOME/'template.html').read_text()
    for name in ['B14','B16']:
        body,joint=model(name)
        page=page.replace('__'+name+'__',body)
    page=page.replace('__JOINT__',joint)
    with tempfile.TemporaryDirectory() as d:
        js=Path(d)/'view.js'
        subprocess.run([deps/'.bin/esbuild',HOME/'viewer.js','--bundle','--minify','--outfile='+str(js)],
                       env=dict(os.environ,NODE_PATH=str(deps)),check=True)
        page=page.replace('__SCRIPT__',js.read_text().replace('</script','<\\/script'))
    (ARCHIVE/'Quick-release.html').write_text(page.replace('__LICENSE__',(deps/'three/LICENSE').read_text()))
