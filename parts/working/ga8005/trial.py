"""Build and locally slice a trial plate for already printed CA158 shells."""
import io
import os
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import trimesh as tm

HERE = Path(__file__).resolve().parent
SENSOR = HERE.parents[1] / 'current/sensor'
sys.path.insert(0, str(SENSOR / 'scripts'))
import build as b
import h2s

SIZES = [10.4, 10.9, 11.4, 11.9, 12.4]
NAME = 'GA8005-fit-H2S'


def render(spec):
    path, diameter, back = spec
    subprocess.run([os.environ.get('OPENSCAD','openscad'),'--hardwarnings',
                    '--export-format','binstl','-o',str(path),
                    '-D',f'bore={diameter}', '-D','backer='+str(bool(back)).lower(),
                    str(HERE/'reducer.scad')],check=True)
    obj = tm.load_mesh(path)
    assert obj.body_count == 1 and obj.is_volume
    b.clear(obj,b.cylinder(diameter-.02,-1,6),'round bore')
    # The washer seats on the inner wall 2.7 mm behind the front face.
    placed = b.end_axis(obj.copy(),18.9,18.5,1,-75.8 if back else -80.1)
    return obj,placed


def create(folder):
    loc = subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles = Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    walls = [tm.load_mesh(io.BytesIO(subprocess.check_output(
                 ['git','show','2835686:parts/current/sensor/'+name], cwd=HERE)),
                 file_type='stl') for name in
             ['keyed/stl/B14.stl','keyed/stl/B16.stl','stl/case/base.stl',
              'stl/case/base-four.stl','stl/case/base-b14.stl']]
    specs = [(folder/f'{diameter:.1f}-{name}.stl',diameter,back)
             for diameter in SIZES for back,name in enumerate(['reducer','washer'])]
    with ThreadPoolExecutor(4) as pool:
        pieces = list(pool.map(render, specs))
    models = []
    for i,((path,diameter,back),(obj,placed)) in enumerate(zip(specs,pieces)):
        if not back:
            annulus = tm.boolean.difference([b.cylinder(diameter+2,.01,3.6),
                                             b.cylinder(diameter+.01,-1,4)])
            b.filled(obj,annulus,'continuous 1 mm bore wall')
            b.clear(placed,pieces[i+1][1],'washer gap')
        for wall in walls:
            b.clear(wall,placed,'seated')
            b.blocked(wall,placed.copy().apply_translation([0,-.1 if back else .1,0]),'seat')
        models.append((path,obj.apply_translation([170+42*(i//2-2),139+42*back,0])))
    plate = folder/(NAME+'.3mf')
    h2s.export_project(folder,profiles,NAME,'compact-shoe',models)
    h2s.verify_models(plate,profiles,'compact-shoe',models)
    h2s.slice_project(folder,NAME)
    result = json.loads((folder/'result.json').read_text())
    assert result['return_code']==0
    print(h2s.plate_estimate(result['sliced_plates'][0],NAME,[p.name for p,_ in models]))
    shutil.copyfile(plate,HERE/plate.name)


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as folder:
        create(Path(folder))
