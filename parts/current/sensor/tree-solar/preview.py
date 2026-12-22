"""Build a portable review page with inline models and a bundled Three.js viewer."""
import base64
import json
import subprocess
from study import (HERE, KEYED, b, c, v, tm, np, parts, fittings, fitted, model,
                   base_items, panel_transform, panel_cable, parked_lead, rot, LIFT, TRAVEL)
from check import p105, move
from print_trial import sample
import joint
import cradle


def previous_channel(df):
    """Previous shallow lip. Viewer reference only, never sent to the slicer."""
    wall,lip,upper,roof = (75.55,69.8,25.95,33.4) if df else (74.95,68.7,25.85,34.4)
    lower = 19.55 if df else 22
    run = np.linspace(wall-lip,0,33)
    rise = .70*run + .30*.75*(-np.expm1(-run/.75))
    outline = [(54,13),(74,13),(81,20),(81,roof),(lip,roof)]
    outline.extend(zip(wall-run,upper+rise))
    outline.append((wall,22.5 if df else lower))
    if df:
        outline.extend([(74.3,22.5),(74.3,lower)])
    rail = cradle.plate(outline+[(54,lower)],-24,0)
    rail.apply_transform(np.array([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]]))
    return tm.boolean.union([rail,cradle.block(-17,-7,52,57,13,15.4)])


def build():
    scene = tm.Scene()
    p = parts('B16')
    poses = {}
    plates = {}
    plate_numbers = iter(range(4,13))

    def add(name, mesh, colour):
        m = mesh.copy()
        m.visual = tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(
            name=colour,baseColorFactor=list(bytes.fromhex(colour))+[255],
            roughnessFactor=.68,metallicFactor=0.))
        scene.add_geometry(m, geom_name=name, node_name=name)

    for k,m in p.items():
        if k.startswith(('Case','Lid','Clip','Seal')):
            add('B16Case' if k=='Case' else k,m,{'Case':'397172','Lid':'eeeade','Seal':'24292d'}.get(k,'e3ded0'))
    add('Tree', v.seated(tm.load_mesh(KEYED.parent/'integral/stl/front-inlay.stl')), 'fff7e2')
    for k,m,col in c.hardware():
        add('Radar'+k,m,'242931')
    for k,m,col in c.gland_parts():
        add('Gland'+k,c.advance(m,*c.SOLAR),col)
    add('B14Case',parts('B14')['Case'],'397172')
    for board in ('B14','B16'):
        for i,m in enumerate(fittings(board)):
            index = i+2 if board=='B14' and i>=2 else i
            add(board+'Port'+str(index),m,'242e36' if index not in (0,2,5,6) else 'acb5b9')
    add('Brace',fitted(),'d1dbd4')
    for k,m in base_items(p):
        if k != 'P105':
            if k in ('Frame','DFFrame'):
                add(k,m,'377773')
            elif k in ('Stop','Pin0','Pin1'):
                add(k,m,'c33c32')
            elif k=='Outlet':
                add('DFBox',b.box([30,30,9.5],[154,0,29.25]),'242930')
                add('DFLead',b.lead([(168,0,29),(209,0,29)],3),'232a34')
            else:
                add('DF'+k,m,'b68840' if k.startswith('Eye') else '252e36')
    for k,m,col in p105.display_parts():
        if k in ('Board','Cells','Junction','Skin'):
            add('PV'+k,move(m,0,0,.14) if k=='Cells' else m,col)
    # Cut through the actual test channel and the maximum panel envelope.
    # Section the FIT0600 through the centre of a mounting eyelet.
    for df,tag in ((False,'RailPV'),(True,'RailDF')):
        window = cradle.block(-24,0,52,82,12,36)
        def section(mesh):
            return tm.boolean.intersection([mesh,window])
        channel = section(move(cradle.rail_sample(df),-24,0,0))
        previous = previous_channel(df)
        add(tag+'Channel',channel,'377773')
        add(tag+'Previous',previous,'377773')
        # Highlight just the material added in the undercut, on its cut face.
        # The tiny offset separates coincident surfaces in the renderer.
        gap = tm.boolean.difference([channel,previous])
        patch = tm.boolean.intersection([gap,cradle.block(-.05,1,65,78,25,33)])
        add(tag+'Added',move(patch,.015,0,0),'ff692c')
        if df:
            parts_df = cradle.panel(True)
            eye = section(move(parts_df['Eye179.5_67.5'],-179.5,0,0))
            sheet = section(move(parts_df['Sheet'],-179.5,0,0))
            add(tag+'Eye',eye,'dc9e45')
            sheet = tm.boolean.difference([sheet,eye])
        else:
            sheet = section(p105.rim())
        add(tag+'Panel',sheet,'466991')
    for cell in range(10):
        add('DFCell'+str(cell), b.box([20,124,.15],[-63+21*cell,0,24.58]),'294866')
    for a,d,rear,pair in model(p):
        if (a,d)==(25,90):
            fork,lug = sample(pair[1])
            fork = rot(fork,-90,0).apply_transform(np.linalg.inv(panel_transform(a,d,rear)))
            # Section the print meshes through the pin axis to show the
            # support-free roof and clearance to the middle finger.
            for name,mesh,colour in [
                ('Fork',move(fork,0,joint.PITCH,-joint.Z_PIN),'e49948'),
                ('Lugs',move(lug,0,joint.PITCH,-joint.Z_PIN),'538e87'),
                ('Pin',joint.pin(),'cc4434')]:
                add('Test'+name,mesh,colour)
                section=tm.boolean.intersection([mesh,cradle.block(-50,50,-40,0,-30,30)])
                add('TestCut'+name,section,colour)
        tag = f'A{a}D{d+90}' + ('R' if rear else 'F')
        poses[tag] = panel_transform(a,d,rear).T.flatten().tolist()
        if d>=0:
            plates[tag] = next(plate_numbers)  # Same sequence as print_trial.layouts.
        else:
            plates[tag] = plates[f'A{a}D180F']
        for i,h in enumerate(pair):
            add(tag+'H'+str(i),h,'de8838' if i==0 else 'f2ac51')
        add(tag+'Lead',panel_cable(a,d,c.SOLAR,rear),'293a3f')
        add(tag+'Parked',parked_lead(a,d,rear),'293a3f')
    glb = scene.export(file_type='glb',include_normals=False)
    data = base64.b64encode(glb).decode()
    js = subprocess.check_output(['esbuild',str(HERE/'view.js'),'--bundle','--global-name=TreeViewer','--minify'],text=True)
    html = (HERE/'view.html').read_text().replace('POSES_DATA',json.dumps(poses | {'lift':LIFT,'travel':TRAVEL,'plates':plates})).replace(
        'MODEL_DATA',data).replace('BUNDLED_JS',js)
    (HERE/'Tree-solar.html').write_text(html)


if __name__ == '__main__':
    build()
