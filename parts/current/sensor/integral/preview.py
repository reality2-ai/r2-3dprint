"""Bundle both fitted models and a local viewer using the existing preview dependencies."""
from pathlib import Path
import base64, os, subprocess, tempfile, json
from verify import ARCHIVE, HOME, holder, SCRIPTS, b, c, p105, r16, build, move, rot, seated, tm, np
import pod


def usb_housing():
    """Illustrative 10 x 4.5 x 6 mm housing, in fixed cradle coordinates."""
    shroud=tm.boolean.difference([b.box([6,4.5,10],[46,-4.65,8.4]),
                                  b.box([5.2,3.5,9],[46.6,-4.65,8.4])])
    yield 'Housing',shroud,'f3eee2'
    for i,colour in enumerate(['383d40','27816c','f2ede4','b64731']):
        z=5.4+i*2
        yield 'Pin'+str(i),b.box([4.2,.5,.5],[46.1,-4.65,z]),'a68546'
        wire=b.lead([(43,-4.65,z),(37,-5.4,z),(30,-8,z),(20,-9,z-1),(8,-9,z-1)],1.26)
        yield 'Wire'+str(i),wire,colour


def model(name, builder=build, destination=None, *, service_lead=None):
    fixed=builder(name)
    keyed='Keeper0' in fixed
    lift = round(fixed['Carrier'].bounds[0,2]-p105.DECK_Z)
    scene=tm.Scene()
    def add(label,m,colour):
        m=rot(m,-90,0).apply_scale(.001)
        m.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(
            name=colour,baseColorFactor=list(bytes.fromhex(colour))+[255],roughnessFactor=.63,metallicFactor=0.))
        scene.add_geometry(m,geom_name=label,node_name=label)
    def mesh(name):
        return tm.load_mesh(HOME/'stl'/(name+'.stl'))
    add('FrontTree',seated(mesh('front-inlay'),flush=keyed),'f2efe6')
    for key,m in fixed.items():
        col={'AntennaBrace':'e59724','Case':'216664','Lid':'f2efe6','PCB':'225c80','Frame':'488a89','Carrier':'426970'}
        if key=='Seal': continue  # added with the hardware below
        add(key,m,col.get(key,'b6c5cb' if key.startswith('BoardScrew') else '254752'))
    for label,m,col in p105.display_parts():
        if label in ('Board','Skin','Cells','Junction'): add('PV'+label,p105.fit(m,25,lift=lift),col)
    add('PVCable',p105.cable(25,0,c.SOLAR,lift=lift),'db6d30')
    add('Seal',move(tm.load_mesh(b.STL/'shared/gasket-closed.stl'),0,0,66.6),'b2522c')
    for key,m,col in c.hardware(): add('Radar'+key,m,col)
    for key,m,col in c.gland_parts(): add('Gland'+key,c.advance(m,*c.SOLAR),col)
    for key,m,col in pod.ports(): add('Port'+key,m,col)
    if name=='B16':
        for key,m,col in pod.connector((0,0,0),'MainPort'):
            if not key.startswith('Jumper'): add('Port'+key,move(rot(m,-90,0),*pod.MAIN),col)
    if keyed and name=='B16':
        import pod_a3, clamp
        # A separate prefix keeps the A3 off the B14, solar and lid views.
        for key,part,col in pod_a3.units():
            add('A3'+key,pod.pod(part),col)
        for key,part,col in pod.parts(fixed['Case']):
            if key.startswith('Jumper_'):
                add('A3'+key,part,col)
        steel=b.bracket_mesh({'welded-plate':tm.load_mesh(b.STL/'shared/welded-plate.stl')})
        add('A3Plate',move(steel,-clamp.TAKEUP,0,-c.DROP),'576975')
        add('A3Studs',move(b.welded_bolts(),-clamp.TAKEUP,0,-c.DROP),'bec9ce')
        for i,y in enumerate(b.COLUMNS):
            add(f'A3Strip{i}',move(clamp.strip(y),-clamp.TAKEUP,0,0),'569386')
            for j,z in enumerate(clamp.CENTRES):
                add(f'A3Nut{i}{j}',move(clamp.nut(y,z),-clamp.TAKEUP,0,0),'c49537')
    for radio in (['LoRa'] if name=='B14' else ['LoRa','WiFi']):
        for i,m in enumerate(b.antenna(radio,2.4)):
            add('Radio'+radio+str(i),c.radio_port(m,radio),'303b41' if i else 'c59442')
    data=json.loads((SCRIPTS/'preview/b14.json').read_text()) if name=='B14' else r16.DATA
    for label,m,col in r16.components(data,b14=name=='B14'):
        add('PCB'+label,m,col)
    for key,m in holder(name).items():
        add(key,m,'118194' if key.startswith('Cell') else 'dcaf64')
    if name=='B14':
        for key,m,col in usb_housing():
            add('BatteryUSB'+key,move(rot(m,90),14.05,-56.7,r16.TOP+2),col)
    details={}
    if name=='B16':
        assembly=scene
        seal=move(tm.load_mesh(b.STL/'shared/gasket-closed.stl'),0,0,66.6)
        # Closed sections cut from actual solids. Keep the spring connected
        # to its parent so the section shows both the toe and the backing.
        sections=[
            ('joint',b.box([29,10,24],[56,-56,66]),[
                ('Shell',fixed['Case'],'216664'),('Cap',fixed['Lid'],'f2efe6'),('Gasket',seal,'df3450')]),
            ('shoe',b.box([112,39,72+lift],[0,91,65+lift/2]),[
                ('Shell',fixed['Case'],'216664'),('End',fixed['Shoe0'],'304d59'),
                ('Deck',fixed['Carrier'],'a8bfbc')]),
            ('riser',b.box([194,11,143],[0,76,151+lift]),[
                ('Support',fixed['Riser0'],'758d97'),('Deck',fixed['Carrier'],'216664'),
                ('Frame',fixed['Frame'],'306069')]),
            ('rail',p105.fit(b.box([92,18,8],[42,83,7.55]),25,lift=lift),[
                ('Rail',fixed['Rail0'],'758d97'),('Frame',fixed['Frame'],'206264')])]
        if keyed:
            sections[0]=('joint',b.box([29,6,24],[56,3,66]),[
                *sections[0][2],('Clip',fixed['Clip01'],'304d59')])
            sections[1][2].extend((k,fixed[k],'304d59') for k in ('Key00','Key01'))
            sections[2][2].append(('Keeper',fixed['Keeper0'],'304d59'))
            sections.extend([
                ('foot',b.box([6,26,45],[35,88,42]),[
                    ('Shell',fixed['Case'],'216664'),('End',fixed['Shoe0'],'304d59')]),
                ('key',b.box([24,14,28],[22,77.75,88+lift]),[
                    ('Key',fixed['Key01'],'304d59'),('End',fixed['Shoe0'],'304d59'),
                    ('Deck',fixed['Carrier'],'a8bfbc')]),
                ('keeper',p105.fit(b.box([59,6,46],[-72,73.5,9]),25),[
                    ('Support',fixed['Riser0'],'758d97'),('Frame',fixed['Frame'],'306069'),
                    ('Keeper',fixed['Keeper0'],'304d59'),('Edge',fixed['Rail0'],'486080')])])
        for view,cutter,items in sections:
            scene=tm.Scene()
            for key,part,col in items:
                cut=tm.boolean.intersection([part,cutter])
                assert cut.volume>0
                if view in ('rail','keeper'):
                    cut.apply_transform(np.linalg.inv(p105.transform(25,0,lift=lift)))
                add(key,cut,col)
            details[view]=base64.b64encode(scene.export(file_type='glb',include_normals=False)).decode()
        # The GLB downloads stay at 25 degrees. The offline viewer also
        # carries both alternative pairs and the matching panel transforms.
        poses=[('A',angle,0) for angle in (15,45)]
        if keyed:
            poses.extend((tag,angle,h) for tag,h in [('L',-90),('R',90)] for angle in (15,25,45))
        variants={(tag,angle,h):builder(name,angle,h) if h else builder(name,angle)
                  for tag,angle,h in poses}
        scene=tm.Scene()
        for stem,label,colour in [('lid-body','LidBody','f2efe6'),('lid-tree','LidTree','107853')]:
            body=move(rot(mesh(stem),180,0),0,0,73)
            if keyed and label=='LidBody':
                # Change only the artwork. Keep the plain rim of the keyed lid.
                patch=b.box([94,86,2],[0,0,73])
                body=tm.boolean.union([tm.boolean.difference([fixed['Lid'],patch]),
                                       tm.boolean.intersection([body,patch])])
                assert body.is_volume and body.body_count==1
            add(label,body,colour)
        for (tag,angle,h),parts in variants.items():
            for label,part in parts.items():
                if label.startswith(('Riser','Rail','Frame','Keeper')):
                    add(f'{tag}{angle}{label}',part,'488a89' if label=='Frame' else '254752')
            for label,m,col in p105.display_parts():
                if label in ('Board','Skin','Cells','Junction'):
                    add(f'{tag}{angle}PV'+label,p105.fit(m,angle,h,lift=lift),col)
            add(f'{tag}{angle}PVCable',p105.cable(angle,h,c.SOLAR,lift=lift),'db6d30')
        if service_lead:
            for tag,angle,h in [('A',25,0),*poses]:
                add(f'{tag}{angle}PVService',service_lead(angle,h),'db6d30')
        details['extra']=base64.b64encode(scene.export(file_type='glb',include_normals=False)).decode()
        for (tag,angle,h),parts in variants.items():
            scene=tm.Scene()
            if h:
                # Follow the rear riser and its transverse keeper.
                index=0 if h>0 else 1
                cutter=b.box([6,210,191],[-68,0,165+lift])
                for label,col in [('Carrier','216664'),('Frame','306069'),
                                  (f'Riser{index}','758d97'),(f'Keeper{index}','304d59')]:
                    cut=tm.boolean.intersection([parts[label],cutter])
                    assert cut.volume>0
                    add(label,cut,col)
                details[f'riser{tag}{angle}']=base64.b64encode(scene.export(file_type='glb',include_normals=False)).decode()
                if angle==25:
                    scene=tm.Scene()
                    inv=np.linalg.inv(p105.transform(angle,h,lift=lift))
                    cutter=b.box([55,6,40],[-73,-np.sign(h)*70.5,6])
                    for label,col in [('Frame','306069'),(f'Riser{index}','758d97'),
                                      (f'Keeper{index}','304d59'),(f'Rail{1-index}','486080')]:
                        cut=tm.boolean.intersection([parts[label].copy().apply_transform(inv),cutter])
                        assert cut.volume>0, (label,tag,angle)
                        add(label,cut,col)
                    details[f'keeper{tag}']=base64.b64encode(scene.export(file_type='glb',include_normals=False)).decode()
                continue
            cutter=b.box([210,11,185],[0,76,170+lift])
            for key,label,col in [('Support','Riser0','758d97'),('Deck','Carrier','216664'),
                                  ('Frame','Frame','306069')]:
                add(key,tm.boolean.intersection([parts[label],cutter]),col)
            if keyed:
                add('Keeper',tm.boolean.intersection([parts['Keeper0'],cutter]),'304d59')
            details[f'riser{angle}']=base64.b64encode(scene.export(file_type='glb',include_normals=False)).decode()
        scene=assembly
    glb=scene.export(file_type='glb',include_normals=False)
    assert len(tm.load_scene(__import__('io').BytesIO(glb),file_type='glb').geometry)==len(scene.geometry)
    (destination or ARCHIVE/f'Integral-{name}.glb').write_bytes(glb)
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
        subprocess.run([deps/'.bin/esbuild',HOME/'viewer.js','--bundle','--minify','--global-name=Integral','--outfile='+str(js)],
                       env=dict(os.environ,NODE_PATH=str(deps)),check=True)
        page=page.replace('__SCRIPT__',js.read_text().replace('</script','<\\/script'))
    (ARCHIVE/'Integral-tabs.html').write_text(page.replace('__LICENSE__',(deps/'three/LICENSE').read_text()))
