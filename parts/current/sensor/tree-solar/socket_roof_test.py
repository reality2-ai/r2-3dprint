"""Build a short H2S socket coupon before committing to a complete case print."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,sys
from print_trial import supported_case,b,tm
from check import read
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'keyed'))
import all_plates as a

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[3]/'sensor'
NAME='MarikoNode-Socket-roof-test-H2S'


def build(work):
    work.mkdir(parents=True,exist_ok=True)
    # Actual open-end socket, cropped below its floor. Z25 is an exact
    # 0.20 mm layer boundary, preserving the full case's layer phase.
    crop=b.box([21,12.5,37],[44,82.25,43.5])
    coupon=tm.boolean.intersection([supported_case(read('B16')),crop])
    assert coupon.is_volume and coupon.body_count==1
    coupon.apply_translation([0,0,-25])
    coupon.apply_translation([-coupon.bounds.mean(0)[0],-coupon.bounds.mean(0)[1],0])
    assert abs(coupon.bounds[0,2])<.001 and abs(coupon.extents[2]-37)<.001
    raw=work/'Socket-roof-test.stl';coupon.export(raw)
    placed=coupon.copy().apply_translation([170,160,0])
    # The whole coupon is within the full case's solid socket modifiers.
    loc=subprocess.check_output(['flatpak','info','--show-location',a.h2s.APP],text=True)
    profiles=Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    presets=a.h2s.settings(profiles,a.PROFILE)
    presets[2].update(top_shell_layers='350',wall_loops='2',bridge_angle='90',
                      bridge_speed=['30']*3,brim_type='outer_only',brim_width='5')
    a.h2s.export_project(work,profiles,NAME,a.PROFILE,[(raw,placed)],presets=presets)
    a.hp.prepare(work/(NAME+'.3mf'),{'Socket roof test - remove front web':[(raw,placed)]},
                 columns=1,settings_for=lambda f:{},bed=a.BEDS['h2s'])
    subprocess.run(a.h2s.studio_command(work)+['--slice','1',str(work/(NAME+'.3mf'))],cwd=work,check=True)
    result=json.loads((work/'result.json').read_text());assert result['return_code']==0
    plate,=result['sliced_plates'];assert not plate['warning_message']
    assert not any('Support' in k for k in plate['feature_type_times'])
    # Confirm the sacrificial mouth is not dropped by the slicer as too thin.
    layers=set()
    for z,kind,x,y,u,v in a.h2s.extrusions(work/'plate_1.gcode',9,26):
        if abs(u-x)>10 and y>165 and v>165:layers.add(z)
    expected={round(9+.2*i,2) for i in range(86)}
    assert expected<=layers,sorted(expected-layers)
    # export_project writes the placed STL over its input filename.
    coupon.export(OUT/'MarikoNode-Socket-roof-test.stl')
    shutil.copyfile(work/(NAME+'.3mf'),OUT/(NAME+'.3mf'))
    report=dict(printer='H2S, 0.4 mm nozzle, ASA',height_mm=37,
                grams=round(sum(f['total_used_g'] for f in plate['filaments']),1),
                minutes=round(plate['total_predication']/60),
                checks=['one watertight body','same 0.20 mm layer phase as the case','mouth web present in every sampled layer','no slice warnings or generated supports'],
                instructions='Print, snip the thin front membrane in the middle and remove both halves. Pare remaining edges flush without prying against the socket roof. Check roof finish and upright fit before printing the case.',
                physical_trial='Pending',
                artifacts={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [OUT/(NAME+'.3mf'),OUT/'MarikoNode-Socket-roof-test.stl']})
    (HERE/'socket-roof-test-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Socket coupon passed:',report['grams'],'g,',report['minutes'],'minutes',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',type=Path,required=True)
    build(parser.parse_args().work.resolve())
