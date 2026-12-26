"""Pack the full inspection page from the same CAD exports as the solar and bridge views."""
from base64 import b64encode
from io import BytesIO
import json
from math import pi
import os
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

import trimesh as tm

from fabricator import CUT_FILES, SHEETS, drawing_pdf
from keeper import split_pin

SRC = Path(__file__).resolve().parent
SENSOR = SRC.parents[1]
OUT = SENSOR/'view'


def extras():
    # Never overlay a second case, port, antenna or solar kit on the H2S scene.
    scene = tm.Scene()
    for source, groups in [
        (OUT/'MarikoNode-73.glb', {
            'Mount': ('Bracket_', 'Pin_Retainer', 'Lock_'),
            'Pod': ('Pod_', 'Hood_', 'Gasket_Pod', 'Sensor_', 'PodPort_', 'ADXL355_',
                    'LIS2DW12_', 'Lugs_', 'CapFix_'),
            'Link': ('Jumper_',),
            'Board16': ('Board_',),
            'Battery16': ('Battery_',),
            'Wiring16': ('Tail_', 'RadarWire_', 'Lead_', 'LoRa_Tail', 'WiFi_Tail'),
        }),
        (SENSOR/'keyed/Keyed-B14.glb', {
            'Board14': ('PCB', 'BoardScrew'),
            'Battery14': ('Battery', 'Cell'),
        }),
    ]:
        meshes = tm.load(source).geometry
        for group, prefixes in groups.items():
            for prefix in prefixes:
                assert any(k.startswith(prefix) for k in meshes), (source, prefix)
            for key, mesh in meshes.items():
                if key.startswith(prefixes):
                    name = group+'_'+key
                    scene.add_geometry(mesh, node_name=name, geom_name=name)
    pin = split_pin().apply_transform(tm.transformations.rotation_matrix(-pi/2, [1, 0, 0]))
    scene.add_geometry(pin.apply_scale(.001), node_name='Mount_Lock_SplitPin', geom_name='Mount_Lock_SplitPin')
    return scene.export(file_type='glb', include_normals=False)


def home_mount():
    """Current flat timber mount and a ghosted B16, using their checked meshes."""
    scene=tm.Scene()
    repo=SENSOR.parents[2]
    def add_mm(name,mesh,colour,metal=0):
        mesh.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(
            baseColorFactor=colour,roughnessFactor=.65,metallicFactor=metal))
        mesh.apply_transform(tm.transformations.rotation_matrix(-pi/2,[1,0,0]))
        mesh.apply_scale(.001)
        scene.add_geometry(mesh,node_name=name,geom_name=name)
    mount=tm.load(repo/'sensor/home-mount/Home-pole-mount.stl').apply_translation([-91,0,-3])
    add_mm('HomeMount',mount,[245,246,246,255])
    timber=tm.creation.box([25,100,170]).apply_translation([-103.5,0,45])
    add_mm('HomeTimber',timber,[151,115,75,255])
    pin=tm.creation.cylinder(radius=3,height=150,sections=64)
    pin.apply_transform(tm.transformations.rotation_matrix(pi/2,[1,0,0]))
    add_mm('HomeKeeper',pin.apply_translation([-82,0,6]),[200,210,216,255],.55)
    for i,(y,z) in enumerate(( (y,z) for y in (-20,20) for z in (18,43) )):
        pieces=[]
        for radius,length,x in ((2,30,-101),(4,3,-84.5)):
            m=tm.creation.cylinder(radius=radius,height=length,sections=48)
            m.apply_transform(tm.transformations.rotation_matrix(pi/2,[0,1,0]))
            pieces.append(m.apply_translation([x,y,z]))
        add_mm('HomeScrew'+str(i),tm.util.concatenate(pieces),[190,200,205,255],.5)
    for key,mesh in tm.load(OUT/'MarikoNode-73.glb').geometry.items():
        if key in ('Body_Shell','Lid_Cover','Front_Tree') or key.startswith('Lid_Clip'):
            scene.add_geometry(mesh,node_name='HomeBox_'+key,geom_name='HomeBox_'+key)
    return scene.export(file_type='glb',include_normals=False)


def drawings(page):
    # Keep the offline page self-contained, including the two steel cut files.
    folder = SENSOR/'fabrication'
    pdf = folder/'MarikoNode-73-bracket.pdf'
    if os.environ.get('VIEWER_ONLY')!='1' or not pdf.exists():
        pdf = drawing_pdf(folder)
    package = BytesIO()
    with ZipFile(package, 'w') as bundle:
        for path in [pdf, *(folder/name for name in CUT_FILES)]:
            bundle.writestr(ZipInfo(path.name), path.read_bytes(), compress_type=ZIP_DEFLATED)
    page = page.replace('__PDF__', b64encode(pdf.read_bytes()).decode())
    page = page.replace('__CUTS__', b64encode(package.getvalue()).decode())
    for name in SHEETS:
        page = page.replace('__'+name+'__', b64encode((folder/(name+'.svg')).read_bytes()).decode())
    return page


def build():
    models = {key: b64encode((OUT/f'MarikoNode-73-{key}.glb').read_bytes()).decode()
              for key in ['rak']}
    models['extras'] = b64encode(extras()).decode()
    models['home'] = b64encode(home_mount()).decode()
    models['router'] = b64encode((SENSOR.parent/'router-heltec/view/MarikoRouter.glb').read_bytes()).decode()
    tree = (SENSOR/'tree-solar/Tree-solar.html').read_text()
    css = tree.split('<style>',1)[1].split('</style>',1)[0]
    controls = tree.split('<aside>',1)[1].split('</aside>',1)[0]
    payload = tree.split('<script>',1)[1].split('</script>',1)[0]
    license_text = (Path(os.environ['NODE_PATH'])/'three/LICENSE').read_text()
    bundle = '/*'+license_text+'*/\n'+Path('out.js').read_text().replace('</script',r'<\/script')
    page = drawings((SRC/'page.html').read_text())
    page = page.replace('__PALETTE__', (SRC/'showcase/palette.css').read_text())
    page = page.replace('__STYLE__',css).replace('__CONTROLS__',controls)
    page = page.replace('__SCRIPT__',bundle).replace('__MODELS__',json.dumps(models))
    (OUT/'MarikoNode-73.html').write_text(page.replace('__TREE__',payload))


if __name__ == '__main__':
    build()
