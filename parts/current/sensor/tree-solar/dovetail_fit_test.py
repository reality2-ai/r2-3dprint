"""Print the existing socket and relieved foot together on one H2S ASA plate."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import sys

import dovetail as d
from check import b, tm, move, rot, read
from print_trial import supported_case
sys.path.insert(0,str(d.HERE.parent/'keyed'))
import all_plates as a

OUT=d.HERE.parents[3]/'sensor'
NAME='MarikoNode-Dovetail-fit-test-H2S'


def build(work):
    work.mkdir(parents=True,exist_ok=True)
    files=[OUT/'MarikoNode-Socket-roof-test.stl',OUT/'MarikoNode-Upright-fit-test.stl']
    meshes=[tm.load_mesh(p) for p in files]
    for mesh in meshes:
        assert mesh.is_volume and mesh.body_count==1
        assert abs(mesh.bounds[0,2])<.001
    # Recover the socket crop's assembly coordinates and compare to current
    # case CAD, so the plate cannot silently pair an obsolete socket/foot.
    crop=b.box([21,12.5,37],[44,82.25,43.5])
    actual=tm.boolean.intersection([supported_case(read('B16')),crop])
    offset=actual.bounds.mean(0)*[1,1,0]+[0,0,25]
    restored=move(meshes[0],*offset)
    assert abs(tm.boolean.difference([restored,actual]).volume)<.01
    assert abs(tm.boolean.difference([actual,restored]).volume)<.01
    foot=tm.boolean.union([d.tail(),b.box([14,10,30],[0,94,61])])
    flat=rot(foot,-90,0)
    flat.apply_translation(-flat.bounds[0])
    assert abs(tm.boolean.difference([flat,meshes[1]]).volume)<.01
    assert abs(tm.boolean.difference([meshes[1],flat]).volume)<.01
    # The membrane is removed before testing the joint. Confirm both the
    # assembly clearance and that leaving it in place prevents insertion.
    clean=tm.boolean.intersection([read('B16'),crop])
    for dx in d.np.linspace(0,d.TRAVEL,45):
        b.clear(move(foot,d.CENTRES[1]+dx,0,0),clean,'coupon insertion')
    assert b.overlap(move(foot,d.CENTRES[1],0,0),actual)>.01
    models=[]
    for file,mesh,cx in zip(files,meshes,(130,205),strict=True):
        placed=mesh.copy().apply_translation([cx,160,mesh.extents[2]/2]-mesh.bounds.mean(0))
        path=work/file.name
        mesh.export(path)
        models.append((path,placed))
    assert models[1][1].bounds[0,0]-models[0][1].bounds[1,0]>16
    loc=subprocess.check_output(['flatpak','info','--show-location',a.h2s.APP],text=True)
    profiles=Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    presets=a.h2s.settings(profiles,a.PROFILE)
    presets[2].update(top_shell_layers='350',wall_loops='2',bridge_angle='90',
        bridge_speed=['30']*3,brim_type='outer_only',brim_width='8',brim_object_gap='0.05')
    a.h2s.export_project(work,profiles,NAME,a.PROFILE,models,presets=presets)
    project=work/(NAME+'.3mf')
    a.hp.prepare(project,{'Dovetail fit - socket and relieved foot':models},
        columns=1,settings_for=lambda f:{},bed=a.BEDS['h2s'])
    a.h2s.verify_models(project,profiles,a.PROFILE,models,presets=presets)
    subprocess.run(a.h2s.studio_command(work)+['--slice','1',str(project)],cwd=work,check=True)
    result=json.loads((work/'result.json').read_text())
    assert result['return_code']==0
    plate,=result['sliced_plates']
    _,grams,minutes=a.h2s.plate_estimate(plate,NAME,[p.name for p in files])
    # Check the original socket layer phase and the removable mouth web.
    layers=set()
    for z,kind,x,y,u,v in a.h2s.extrusions(work/'plate_1.gcode',9,26):
        if 119<x<141 and 119<u<141 and abs(u-x)>10 and y>165 and v>165:
            layers.add(z)
    expected={round(9+.2*i,2) for i in range(86)}
    assert expected<=layers,sorted(expected-layers)
    shutil.copyfile(project,OUT/project.name)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    report=dict(date='2027-01-01',printer='H2S, 0.4 mm nozzle, ASA',
        plate_count=1,objects=[p.name for p in files],grams=grams,minutes=minutes,
        male_vertical_relief_mm=d.FIT_CLEARANCE,male_back_relief_mm=d.BACK_RELIEF,
        checks=['both saved meshes match current CAD','original print faces and socket layer phase retained',
                '45 insertion samples clear the cleaned socket','intact socket membrane blocks the foot',
                'two objects sliced without warnings or generated supports','socket membrane present in all sampled layers'],
        instructions='Print both parts. Cool and trim the brims. Snip the socket mouth membrane in the middle, remove both halves and pare remnants flush. Slide the foot in by hand from the open end toward the stop. Do not hammer.',
        limitation='Same fit as selected comparison foot 2. A single socket sample does not test the spacing of both feet, case distortion or loaded retention.',
        source_sha256={str(p.relative_to(d.HERE.parents[3])):sha(p) for p in files},
        project_sha256=sha(OUT/project.name))
    (d.HERE/'dovetail-fit-test-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',type=Path,required=True)
    build(parser.parse_args().work.resolve())
