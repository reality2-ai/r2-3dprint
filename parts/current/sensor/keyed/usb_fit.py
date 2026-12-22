"""Gauge the early D-hole retrofit and build a one-plate H2S fit test."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from check import HERE, b, tm
import h2s

NAME = 'GA8005-USB-fit-H2S'


def render(folder, name):
    path = folder / f'{name}.stl'
    subprocess.run([os.getenv('OPENSCAD','openscad'), '--hardwarnings',
                    '--export-format', 'binstl', '-D', f'sample="{name}"',
                    '-o', path, HERE/'usb_fit.scad'], check=True)
    mesh = tm.load_mesh(path)
    assert mesh.is_volume and mesh.body_count == 1
    return mesh


def build(folder):
    old, wall, reducer, washer = [render(folder, name) for name in
                                   ('old-wall', 'wall', 'reducer', 'washer')]
    b.clear(wall, b.end_axis(b.cylinder(11.38,-1,6),0,14), 'upright bore')
    front = b.end_axis(reducer.copy(),.4,14,1,-1.6)
    rear = b.end_axis(washer.copy(),.4,14,1,2.7)
    thread = b.end_axis(b.cylinder(11.38,-3,9),.4,14)
    for part, step in ((front,.1),(rear,-.1)):
        b.clear(old,part,'retrofit seat')
        b.blocked(old,part.copy().apply_translation([0,step,0]),'flange stop')
        b.clear(part,thread,'thread clearance')
    b.clear(front,rear,'nut clamps the wall')
    b.clear(old,thread,'thread through original case')
    loc = subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles = Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    models = [(folder/f'{name}.stl', mesh.apply_translation([x,y,0]))
              for name,mesh,x,y in [('reducer',reducer,126,160),
                                    ('washer',washer,170,160), ('wall',wall,214,155)]]
    h2s.export_project(folder,profiles,NAME,'compact-shoe',models)
    project = folder/(NAME+'.3mf')
    h2s.verify_models(project,profiles,'compact-shoe',models)
    h2s.slice_project(folder,NAME)
    result = json.loads((folder/'result.json').read_text())
    assert result['return_code']==0
    print(h2s.plate_estimate(result['sliced_plates'][0],NAME,[p.name for p,_ in models]))
    shutil.copyfile(project,HERE/'upgrades'/project.name)


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as work:
        build(Path(work))
