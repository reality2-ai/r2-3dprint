"""Bundle both fitted models and a local viewer using the existing preview dependencies."""
from pathlib import Path
import base64, os, subprocess, tempfile, json
from verify import HOME, SCRIPTS, b, c, p105, r16, build, move, rot, seated, tm, np
import pod


def model(name):
    fixed=build(name)
    scene=tm.Scene()
    def add(label,m,colour):
        m=rot(m,-90,0).apply_scale(.001)
        m.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(
            name=colour,baseColorFactor=list(bytes.fromhex(colour))+[255],roughnessFactor=.63,metallicFactor=0.))
        scene.add_geometry(m,geom_name=label,node_name=label)
    def mesh(name):
        return tm.load_mesh(HOME/'stl'/(name+'.stl'))
    add('FrontTree',seated(mesh('front-inlay')),'f2efe6')
    for key,m in fixed.items():
        col={'Case':'216664','Lid':'f2efe6','PCB':'225c80','Frame':'488a89','Carrier':'426970'}
        add(key,m,col.get(key,'b6c5cb' if key.startswith('BoardScrew') else '254752'))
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
    details={}
    if name=='B16':
        assembly=scene
        seal=move(tm.load_mesh(b.STL/'shared/gasket-closed.stl'),0,0,66.6)
        # Closed sections cut from actual solids. Keep the spring connected
        # to its parent so the section shows both the toe and the backing.
        for view,cutter,items in [
            ('joint',b.box([29,10,24],[56,-56,66]),[
                ('Shell',fixed['Case'],'216664'),('Cap',fixed['Lid'],'f2efe6'),('Gasket',seal,'df3450')]),
            ('shoe',b.box([112,39,70],[0,91,64]),[
                ('Shell',fixed['Case'],'216664'),('End',fixed['Shoe0'],'304d59'),
                ('Deck',fixed['Carrier'],'a8bfbc')]),
            ('riser',b.box([194,11,143],[0,76,151]),[
                ('Support',fixed['Riser0'],'758d97'),('Deck',fixed['Carrier'],'216664'),
                ('Frame',fixed['Frame'],'306069')]),
            ('rail',p105.fit(b.box([54,18,8],[32,83,7.55]),25),[
                ('Rail',fixed['Rail0'],'758d97'),('Frame',fixed['Frame'],'206264')])]:
            scene=tm.Scene()
            for key,part,col in items:
                cut=tm.boolean.intersection([part,cutter])
                assert cut.volume>0
                if view=='rail':
                    cut.apply_transform(np.linalg.inv(p105.transform(25,0)))
                add(key,cut,col)
            details[view]=base64.b64encode(scene.export(file_type='glb',include_normals=False)).decode()
        # The GLB downloads stay at 25 degrees. The offline viewer also
        # carries both alternative pairs and the matching panel transforms.
        variants={angle:build(name,angle) for angle in (15,35)}
        scene=tm.Scene()
        for stem,label,colour in [('lid-body','LidBody','f2efe6'),('lid-tree','LidTree','107853')]:
            add(label,move(rot(mesh(stem),180,0),0,0,73),colour)
        for angle,parts in variants.items():
            for label,part in parts.items():
                if label.startswith(('Riser','Rail','Frame')):
                    add(f'A{angle}{label}',part,'488a89' if label=='Frame' else '254752')
            for label,m,col in p105.display_parts():
                if label in ('Board','Skin','Cells','Junction'):
                    add(f'A{angle}PV'+label,p105.fit(m,angle),col)
            add(f'A{angle}PVCable',p105.cable(angle,0,c.SOLAR),'db6d30')
        details['extra']=base64.b64encode(scene.export(file_type='glb',include_normals=False)).decode()
        for angle,parts in variants.items():
            scene=tm.Scene()
            cutter=b.box([210,11,185],[0,76,170])
            for key,label,col in [('Support','Riser0','758d97'),('Deck','Carrier','216664'),
                                  ('Frame','Frame','306069')]:
                add(key,tm.boolean.intersection([parts[label],cutter]),col)
            details[f'riser{angle}']=base64.b64encode(scene.export(file_type='glb',include_normals=False)).decode()
        scene=assembly
    glb=scene.export(file_type='glb',include_normals=False)
    assert len(tm.load_scene(__import__('io').BytesIO(glb),file_type='glb').geometry)==len(scene.geometry)
    (HOME/f'Integral-{name}.glb').write_bytes(glb)
    return base64.b64encode(glb).decode(), details


if __name__=='__main__':
    deps=Path(os.environ.get('NODE_PATH', SCRIPTS/'preview/node_modules'))
    page=(HOME/'template.html').read_text()
    for name in ['B14','B16']:
        body,details=model(name)
        page=page.replace('__'+name+'__',body)
    for key,model_data in details.items():
        page=page.replace('__'+key+'__',model_data)
    with tempfile.TemporaryDirectory() as d:
        js=Path(d)/'view.js'
        subprocess.run([deps/'.bin/esbuild',HOME/'viewer.js','--bundle','--minify','--outfile='+str(js)],
                       env=dict(os.environ,NODE_PATH=str(deps)),check=True)
        page=page.replace('__SCRIPT__',js.read_text().replace('</script','<\\/script'))
    (HOME/'Integral-tabs.html').write_text(page.replace('__LICENSE__',(deps/'three/LICENSE').read_text()))
