"""Bundle an offline comparison of the two cradles and their panel envelopes."""
import base64
import subprocess
import json
import os
from pathlib import Path
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'current/sensor/tree-solar'))
from study import cradle as stock
from cradle import cradle, tm, latch, DROP
from study import joint, move, rot
import plate_plan as plan

scene = tm.Scene()


def add(name, m):
    scene.add_geometry(m, geom_name=name, node_name=name)


def previous_mesh(project, number):
    with ZipFile(HERE/'earlier'/project) as z:
        obj=ET.fromstring(z.read(f'3D/Objects/object_{number}.model'))
    vertices = [[float(v.get(k)) for k in 'xyz'] for v in obj.findall('.//{*}vertex')]
    faces = [[int(f.get(k)) for k in ('v1','v2','v3')] for f in obj.findall('.//{*}triangle')]
    frame=tm.Trimesh(vertices,faces)
    assert frame.is_volume and frame.body_count==1
    return frame


def earlier(df, project):
    # Align the previous centred bed meshes by the feet and rear edge.
    frame = previous_mesh(project, 5 if df else 1)
    return frame.apply_translation(stock.cradle(df).bounds[0]-frame.bounds[0])


for df, tag in enumerate(('P105', 'FIT0600')):
    add(tag+'Slim', cradle(df))
    add(tag+'Earlier', earlier(df,'Solar-cradles-H2S.3mf'))
    add(tag+'Low12', earlier(df,'Low-12mm-H2S.3mf'))
    add(tag+'Stock', earlier(df,'Full-rails-H2S.3mf'))
    for k, m in stock.reference_panel(df).items():
        add(tag+'Panel'+k, m)
for i,s in enumerate((-1,1)):
    add('Pin'+str(i), move(joint.pin(), 0, s*joint.PITCH, joint.Z_PIN))
original = previous_mesh('Full-rails-H2S.3mf',4)
add('Stop',move(rot(move(original,23-original.bounds[1,0],0,0),90,1),-98.05,0,0))
add('StopLow', latch())
old_key = previous_mesh('Low-12mm-H2S.3mf',4)
old_key = move(old_key,23-old_key.bounds[1,0],0,0)
add('Stop12', move(rot(old_key,90,1),-98.05,0,0))
data = base64.b64encode(scene.export(file_type='glb', include_normals=False)).decode()
js = subprocess.check_output(['esbuild', str(HERE/'compare.js'), '--bundle', '--minify'], text=True)
html = (HERE/'template.html').read_text().replace('INLINE_MODEL', data).replace('INLINE_JS', js).replace('PLATES_DATA',json.dumps(plan.viewer_plates()))
browser = os.environ.get('CHROME') or str(sorted(
    (Path.home()/'.cache/ms-playwright').glob('chromium_headless_shell-*/*/chrome-headless-shell'))[-1])
with tempfile.TemporaryDirectory() as folder:
    page = Path(folder)/'capture.html'
    page.write_text(html.replace('INLINE_STILLS','{}').replace('DROP_MM',json.dumps(DROP)))
    cmd = [browser,'--headless','--use-angle=swiftshader','--enable-unsafe-swiftshader',
           '--window-size=1512,900','--virtual-time-budget=6000','--dump-dom',page.as_uri()+'#capture']
    raw = subprocess.check_output(cmd,text=True)
    stills = json.loads(raw.split('<body>',1)[1].split('</body>')[0])
    assert len(stills)==32 and len(set(stills.values()))==32 and all(x.startswith('data:image/') for x in stills.values())
(HERE/'Cradles.html').write_text(html.replace('INLINE_STILLS', json.dumps(stills)).replace('DROP_MM',json.dumps(DROP)))
