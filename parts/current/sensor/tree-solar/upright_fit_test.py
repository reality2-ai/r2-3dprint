"""One relieved dovetail foot, printed on the same face as the full upright."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import sys

import dovetail as d
from check import b, tm, move, rot
sys.path.insert(0,str(d.HERE.parent/'keyed'))
import all_plates as a

OUT=d.HERE.parents[3]/'sensor'
NAME='MarikoNode-Upright-fit-test-H2S'


def build(work):
    work.mkdir(parents=True,exist_ok=True)
    # A short grip behind the socket; the full mating surface is unchanged.
    sample=tm.boolean.union([d.tail(),b.box([14,10,30],[0,94,61])])
    assert sample.is_volume and sample.body_count==1
    b.clear(sample,d.socket(),'sample seated')
    for dx in d.np.linspace(0,d.TRAVEL,45):
        b.clear(move(sample,dx,0,0),d.socket(),'sample insertion')
    printed=rot(sample,-90,0)
    printed.apply_translation(-printed.bounds[0])
    placed=printed.copy().apply_translation([170,160,printed.extents[2]/2]-printed.bounds.mean(0))
    raw=work/'Relieved-upright-foot.stl'
    printed.export(raw)
    loc=subprocess.check_output(['flatpak','info','--show-location',a.h2s.APP],text=True)
    profiles=Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    presets=a.h2s.settings(profiles,a.PROFILE)
    presets[2].update(top_shell_layers='350',wall_loops='2',brim_type='outer_only',
                      brim_width='8',brim_object_gap='0.05')
    models=[(raw,placed)]
    a.h2s.export_project(work,profiles,NAME,a.PROFILE,models,presets=presets)
    project=work/(NAME+'.3mf')
    a.hp.prepare(project,{f'Upright foot - {d.FIT_CLEARANCE:.2f} mm faces + {d.BACK_RELIEF:.2f} mm back':models},
                 columns=1,settings_for=lambda f:{},bed=a.BEDS['h2s'])
    a.h2s.verify_models(project,profiles,a.PROFILE,models,presets=presets)
    subprocess.run(a.h2s.studio_command(work)+['--slice','1',str(project)],cwd=work,check=True)
    result=json.loads((work/'result.json').read_text())
    assert result['return_code']==0
    plate,=result['sliced_plates']
    assert not plate['warning_message']
    assert not any('Support' in k for k in plate['feature_type_times'])
    stl=OUT/'MarikoNode-Upright-fit-test.stl'
    printed.export(stl)
    shutil.copyfile(project,OUT/project.name)
    report=dict(printer='H2S, 0.4 mm nozzle, ASA',male_face_relief_mm=d.FIT_CLEARANCE,
        male_back_relief_mm=d.BACK_RELIEF,back_gap_mm=.2+d.BACK_RELIEF,
        grams=round(sum(f['total_used_g'] for f in plate['filaments']),1),
        minutes=round(plate['total_predication']/60),size_mm=printed.extents.round(4).tolist(),
        checks=['watertight single body','same mating surfaces and print face as upright',
                'full insertion clears existing socket','slice without warnings or generated supports'],
        instructions='Cool and trim the brim. Remove the socket web and trim its remnants flush. Slide into an undamaged existing dovetail case by hand. Stop if it binds; do not hammer. Test all four sockets before printing a full pair.',
        physical_trial='Same fit as comparison foot 2, selected after the user reported it fitted easiest. Full two-foot assembly and load tests pending.',
        artifacts={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [stl,OUT/project.name]})
    (d.HERE/'upright-fit-test-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',type=Path,required=True)
    build(parser.parse_args().work.resolve())
