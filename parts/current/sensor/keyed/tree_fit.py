"""Print just the upright wall and the unchanged tree using H2S shell settings."""
from pathlib import Path
import json
import shutil
import subprocess
import tempfile

from all_plates import PROFILE, h2s, hp, overrides
from check import UPGRADES, b, read, tm, v
from inlay import check_lugs

NAME = 'Flush-tree-fit-H2S'


def build(work):
    # A slice of the floor keeps the actual drafted front upright.
    window = b.box([14,50,52],[48,0,26])
    wall, other = [tm.boolean.intersection([read(k), window]) for k in ('B16','B14')]
    for sample in (wall, other):
        assert sample.is_volume and sample.body_count == 1
    b.filled(other,wall,'same tree pocket on both boards')
    b.filled(wall,other,'same backing on both boards')
    models = []
    for name, mesh, centre in [('01-wall-B16',wall,(145,160)),
                                ('02-front-inlay',v.load('front-inlay'),(195,160))]:
        mesh.apply_translation([*centre,mesh.extents[2]/2]-mesh.bounds.mean(axis=0))
        models.append((Path(name+'.stl'),mesh))
    loc = subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles = Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    project = work/(NAME+'.3mf')
    h2s.export_project(work,profiles,NAME,PROFILE,models)
    hp.prepare(project,{'B14 + B16 - flush tree fit':models},settings_for=overrides)
    h2s.verify_models(project,profiles,PROFILE,models)
    h2s.slice_project(work,NAME)
    result=json.loads((work/'result.json').read_text())
    assert result['return_code']==0,result['error_string']
    plate, = result['sliced_plates']
    print(h2s.plate_estimate(plate,NAME,[path.name for path,_ in models]))
    check_lugs(work/'plate_1.gcode',(195,160))
    shutil.copyfile(project,UPGRADES/project.name)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        build(Path(tmp))
