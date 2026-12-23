"""Two bench cradles with fixed bridge-end stops. Dimensions in mm."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SENSOR = HERE.parents[1]/'current/sensor'
sys.path[:0] = [str(SENSOR/p) for p in ('tree-solar','keyed','scripts','scripts/preview')]
from study import cradle, np
from motion import check_drop
import h2s
import h2s_plates as hp
import print_trial as solar
from printer_profiles import PROFILE

NAME = 'Drop-in-solar-H2S'
PANELS = {'P105':1,'FIT0600':2}


def build(tmp):
    groups = {}
    for name,index in PANELS.items():
        df = name=='FIT0600'
        frame = cradle.cradle(df)
        check_drop(df, frame, cradle.entrance_stops(df))
        base = np.array([*solar.CRADLE['h2s'],frame.extents[2]/2])
        frame.apply_translation(base-frame.bounds.mean(axis=0))
        groups[name+' - drop in'] = [(Path(f'{index:02}-01-{name}.stl'),frame)]
    models = [row for rows in groups.values() for row in rows]
    profiles = Path(subprocess.check_output(['flatpak','info','--show-location',h2s.APP],
                                            text=True).strip())/'files/share/BambuStudio/profiles/BBL'
    project = tmp/(NAME+'.3mf')
    h2s.export_project(tmp,profiles,NAME,PROFILE,models)
    hp.prepare(project,groups,columns=2,settings_for=lambda _:dict(brim_type='outer_only',brim_width='8'))
    for i,(_,m) in enumerate(models):
        m.apply_translation(hp.origin(i))
    solar.fine_lips(project,models)
    h2s.verify_models(project,profiles,PROFILE,models)
    h2s.slice_project(tmp,NAME)
    result=json.loads((tmp/'result.json').read_text())
    assert result['return_code']==0, result['error_string']
    for (name,i),plate in zip(PANELS.items(),result['sliced_plates'],strict=True):
        print(h2s.plate_estimate(plate,name,[models[i-1][0].name]))
    solar.verify_fork_roofs(tmp,PANELS,solar.CRADLE['h2s'])
    solar.verify_lip_paths(tmp,PANELS,solar.CRADLE['h2s'])
    shutil.copyfile(project,HERE/project.name)


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as work:
        build(Path(work))
