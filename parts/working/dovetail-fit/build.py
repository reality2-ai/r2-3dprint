"""Two tighter male coupons for comparison in the existing socket; no production edits."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOLAR=ROOT/'parts/current/sensor/tree-solar'
sys.path.insert(0,str(SOLAR))
import dovetail as d
from check import b,tm,rot,move,read
sys.path.insert(0,str(SOLAR.parent/'keyed'))
import all_plates as a

OUT=ROOT/'sensor/dovetail-fit'
NAME='MarikoNode-Dovetail-fit-comparison-H2S'
TRIALS=[(1,.20,.05),(2,.15,.05)]


def foot(relief,back,marks):
    previous=d.FIT_CLEARANCE,d.BACK_RELIEF
    try:
        d.FIT_CLEARANCE,d.BACK_RELIEF=relief,back
        tail=d.tail()
    finally:
        d.FIT_CLEARANCE,d.BACK_RELIEF=previous
    # One/two raised bars on the grip, clear of every mating face.
    labels=[b.box([1.2,.7,6],[x,88.75,68]) for x in ([0] if marks==1 else [-2,2])]
    return tm.boolean.union([tail,b.box([14,10,30],[0,94,61]),*labels])


def build(work):
    work.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    crop=b.box([21,12.5,37],[44,82.25,43.5])
    clean=tm.boolean.intersection([read('B16'),crop])
    models=[]
    records=[]
    printed=[]
    for (marks,relief,back),cx in zip(TRIALS,(130,205),strict=True):
        solid=foot(relief,back,marks)
        assert solid.is_volume and solid.body_count==1
        for dx in d.np.linspace(0,d.TRAVEL,45):
            for dz in (-.05,0,.05):
                b.clear(move(solid,d.CENTRES[1]+dx,0,dz),clean,'coupon insertion')
        for delta in [(0,.6,0),(0,-.6,0),(0,0,.6),(0,0,-.6),(-.6,0,0)]:
            assert b.overlap(move(solid,d.CENTRES[1]+delta[0],delta[1],delta[2]),clean)>.01
        mesh=rot(solid,-90,0)
        mesh.apply_translation(-mesh.bounds[0])
        assert abs(mesh.extents[2]-16.95)<.00001
        stem=f'{marks}-bar-foot'
        mesh.export(OUT/(stem+'.stl'))
        path=work/(stem+'.stl')
        placed=mesh.copy().apply_translation([cx,160,mesh.extents[2]/2]-mesh.bounds.mean(0))
        mesh.export(path)
        models.append((path,placed))
        printed.append(mesh)
        records.append(dict(mark_bars=marks,vertical_clearance_per_side_mm=relief,
                            back_relief_mm=back,nominal_back_gap_mm=.2+back,
                            print_depth_mm=round(mesh.extents[2],4),stl=stem+'.stl'))
    loc=subprocess.check_output(['flatpak','info','--show-location',a.h2s.APP],text=True)
    profiles=Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    presets=a.h2s.settings(profiles,a.PROFILE)
    presets[2].update(top_shell_layers='350',wall_loops='2',bridge_angle='90',
        bridge_speed=['30']*3,brim_type='outer_only',brim_width='8',brim_object_gap='0.05')
    a.h2s.export_project(work,profiles,NAME,a.PROFILE,models,presets=presets)
    project=work/(NAME+'.3mf')
    a.hp.prepare(project,{'Compare 1 and 2 bars - reuse test socket':models},
                 columns=1,settings_for=lambda f:{},bed=a.BEDS['h2s'])
    a.h2s.verify_models(project,profiles,a.PROFILE,models,presets=presets)
    subprocess.run(a.h2s.studio_command(work)+['--slice','1',str(project)],cwd=work,check=True)
    result=json.loads((work/'result.json').read_text())
    assert result['return_code']==0
    plate,=result['sliced_plates']
    _,grams,minutes=a.h2s.plate_estimate(plate,NAME,[p.name for p,_ in models])
    # The previous 0.15 back relief lost the Z17 layer at 0.20 mm layers.
    # Confirm both candidates actually restore it in their printed heads.
    seen=[set(),set()]
    for z,kind,x,y,u,v in a.h2s.extrusions(work/'plate_1.gcode',16.6,17.2):
        if kind!='Outer wall':continue
        for i,cx in enumerate((130,205)):
            if max(abs(x-cx),abs(u-cx))<8:
                seen[i].add(z)
    for layers in seen:assert 17 in layers and max(layers)==17,layers
    shutil.copyfile(project,OUT/project.name)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    report=dict(date='2027-01-01',status='Comparison coupons; see selection.json for the selected production fit',
        printer='H2S, 0.4 mm nozzle, ASA, 0.20 mm layers',grams=grams,minutes=minutes,
        candidates=records,printed_head_top_layer_mm=17,
        preceding_loose_coupon_head_top_layer_mm=16.8,
        checks=['one watertight solid per marked foot','135 insertion samples per foot',
                'capture in Y/Z and against closed X stop','saved project matches both meshes',
                'no slice warnings or generated supports','both heads reach Z17 in actual toolpaths'],
        physical_trial='User selected number 2 after reporting it fitted easiest. Full assembly seating and loading remain untested.',
        limitation='Does not validate two-foot spacing, case warping, loaded retention or wind strength.',
        source_sha256={str(p.relative_to(ROOT)):sha(p) for p in [HERE/'build.py',SOLAR/'dovetail.py',ROOT/'sensor/MarikoNode-Socket-roof-test.stl']},
        artifacts={p.name:sha(p) for p in [OUT/project.name,*(OUT/r['stl'] for r in records)]})
    (HERE/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',type=Path,required=True)
    build(parser.parse_args().work.resolve())
