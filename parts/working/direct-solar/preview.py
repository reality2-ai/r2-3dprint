"""Build a portable review page with inline models and a bundled Three.js viewer."""
import base64
import json
import subprocess
from study import (HERE, KEYED, b, c, v, tm, np, parts, fittings, fitted, model,
                   base_items, panel_transform, panel_cable, rot)
from check import p105, move
from print_trial import sample
import joint


def build():
    scene = tm.Scene()
    p = parts('B16')
    poses = {}

    def add(name, mesh, colour):
        m = mesh.copy()
        m.visual = tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(
            name=colour,baseColorFactor=list(bytes.fromhex(colour))+[255],
            roughnessFactor=.68,metallicFactor=0.))
        scene.add_geometry(m, geom_name=name, node_name=name)

    for k,m in p.items():
        if k.startswith(('Case','Lid','Clip','Seal')):
            add(k,m,{'Case':'397172','Lid':'eeeade','Seal':'24292d'}.get(k,'e3ded0'))
    add('Tree', v.seated(tm.load_mesh(KEYED.parent/'integral/stl/front-inlay.stl')), 'fff7e2')
    for k,m,col in c.hardware():
        add('Radar'+k,m,'242931')
    for k,m,col in c.gland_parts():
        add('Gland'+k,c.advance(m,*c.SOLAR),col)
    for i,m in enumerate(fittings('B16')):
        add('Port'+str(i), m, '242e36' if i not in (0,2,5,6) else 'acb5b9')
    add('Brace',fitted(),'d1dbd4')
    for k,m in base_items(p):
        if k != 'P105':
            colour = '538e87' if k=='Frame' else '322f2c' if k=='FIT0600' else 'cc4434' if k.startswith('Pin') else '244c59'
            add(k,m,colour)
    for k,m,col in p105.display_parts():
        if k in ('Board','Cells','Junction','Skin'):
            add('PV'+k,m,col)
    for a,d,pair in model(p):
        if (a,d)==(25,90):
            fork,lug = sample(joint.frame(),pair[1])
            fork = rot(fork,-90,0).apply_transform(np.linalg.inv(panel_transform(a,d)))
            add('TestFork',move(fork,0,joint.PITCH,-joint.Z_PIN),'e49948')
            add('TestLugs',move(rot(lug,180,0),0,joint.PITCH,-joint.Z_PIN),'538e87')
            add('TestPin',joint.pin(),'cc4434')
        tag = f'A{a}D{d+90}'
        poses[tag] = panel_transform(a,d).T.flatten().tolist()
        for i,h in enumerate(pair):
            add(tag+'H'+str(i),h,'de8838' if i==0 else 'f2ac51')
        add(tag+'Lead',panel_cable(a,d,c.SOLAR),'293a3f')
    glb = scene.export(file_type='glb',include_normals=False)
    data = base64.b64encode(glb).decode()
    js = subprocess.check_output(['esbuild',str(HERE/'view.js'),'--bundle','--minify'],text=True)
    html = (HERE/'view.html').read_text().replace('POSES_DATA',json.dumps(poses)).replace(
        'MODEL_DATA',data).replace('BUNDLED_JS',js)
    (HERE/'Five-piece-solar.html').write_text(html)


if __name__ == '__main__':
    build()
