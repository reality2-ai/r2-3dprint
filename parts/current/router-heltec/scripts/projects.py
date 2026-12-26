"""Build the three complete Heltec projects using the same plate numbers."""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parents[1]
OUT = HERE.parents[2] / 'router-heltec'
SENSOR = HERE.parent / 'sensor'
sys.path[:0] = [str(SENSOR/'scripts'), str(SENSOR/'keyed')]
import h2s
import h2s_plates as hp
from printer_profiles import BEDS, PROFILE, petg_settings

PRINTERS = {'mini':'A1-mini', 'a1':'A1', 'h2s':'H2S'}
# Offsets from bed centre. Keep covers separate so both board options can use them.
PLATES = {
    'Base': [('base',0,0)],
    'Display lid - tree': [('lid',0,0)],
    'Port covers': [('hdmi-cover',-48,0), ('sd-cover',0,0), ('usb-cover',48,0)],
    'Heltec and GPS': [('heltec-cradle',-39,0), ('gps-holder',19,0), ('gps-keeper',56,0)],
    'Contrasting tree': [('logo-inlay',0,0)],
    'Alternative - outline tree': [('lid-outline',0,0)],
    'Shared sensor lid clips': [('lid-clip',x,0) for x in (-45,-15,15,45)],
}


def settings(profiles, printer):
    if printer == 'h2s':
        machine, _, process = h2s.settings(profiles,PROFILE)
        filament = h2s.preset(profiles/'filament','Generic PETG @BBL H2S')
        process.update(name='Mariko Router PETG 0.20 @BBL H2S')
    else:
        machine, filament, process = petg_settings(profiles, printer)
    slots = 3 if printer == 'h2s' else 1
    process.update(wall_loops='4', top_shell_layers='5', bottom_shell_layers='5',
                   sparse_infill_density='25%', sparse_infill_pattern='gyroid',
                   enable_support='0', brim_type='outer_only', brim_width='5',
                   brim_object_gap='0.15', bridge_speed=['30']*slots, bridge_angle='0',
                   initial_layer_speed=['20']*slots, initial_layer_infill_speed=['30']*slots)
    return machine,filament,process


def overrides(file):
    if 'logo-' in file.stem:
        return dict(brim_type='no_brim',wall_generator='arachne',top_shell_layers='6')
    return {}


def check_base_roofs(gcode,cx,cy):
    result=[]
    for x,y in ((15,0),(91,0),(12.5,144),(127.5,144)):
        x+=cx-70;y+=cy-72
        def spans(z,kind,width):
            return [(u,v,a,b) for _,k,u,v,a,b in h2s.extrusions(gcode,z,z)
                    if k==kind and abs(v-b)<.01 and abs(v-y)<width
                    and min(u,a)<x-6 and max(u,a)>x+6
                    and min(u,a)>x-10 and max(u,a)<x+10]
        mouth=spans(24.2,'Overhang wall',3)
        roof=spans(24.6,'Bridge',7)
        assert len(mouth)>=4 and len(roof)>=5,(x,y,len(mouth),len(roof))
        result.append(dict(centre_mm=[x-cx+70,y-cy+72],mouth_spans=len(mouth),roof_bridges=len(roof)))
    return result


def build(tmp, profiles, printer):
    name = 'MarikoRouter-' + PRINTERS[printer]
    bed = BEDS[printer]
    cx,cy = (d/2 for d in bed)
    plates = {}
    for i,(label,items) in enumerate(PLATES.items(),1):
        hp.PLATES[label] = [(str(HERE/'stl'/('router-heltec-'+part)),cx+x,cy+y,0)
                            for part,x,y in items]
        plates[label] = [(Path(f'{i:02}-{file.name}'),m)
                         for file,m in hp.layout(label,bed=bed,margin=8,clearance=12)]
    models = [pair for group in plates.values() for pair in group]
    assert len(models)==14 and len(list((HERE/'stl').glob('*.stl')))==11
    presets = settings(profiles,printer)
    h2s.export_project(tmp,profiles,name,PROFILE,models,presets=presets)
    project = tmp/(name+'.3mf')
    hp.prepare(project,plates,columns=3,bed=bed,settings_for=overrides)
    for i,group in enumerate(plates.values()):
        for _,mesh in group:
            mesh.apply_translation(hp.origin(i,3,bed))
    h2s.verify_models(project,profiles,PROFILE,models,presets=presets)
    h2s.slice_project(tmp,name)
    result = json.loads((tmp/'result.json').read_text())
    assert result['return_code']==0
    checks=[]
    for i,(plate,label) in enumerate(zip(result['sliced_plates'],plates,strict=True),1):
        assert not plate['warning_message'],plate['warning_message']
        assert not any('Support' in k for k in plate['feature_type_times'])
        checks.append(dict(plate=i,label=label,minutes=round(plate['total_predication']/60),grams=round(sum(f['total_used_g'] for f in plate['filaments']),1)))
        assert plate['id']==i and plate['filament_change_times']==0
        print(i,*h2s.plate_estimate(plate,label,[f.name for f,_ in plates[label]]),flush=True)
        if label=='Base':checks[-1]['catch_roofs']=check_base_roofs(tmp/f'plate_{i}.gcode',cx,cy)
        if PLATES[label][0][0] in ('lid','lid-outline'):
            # Confirm the pocket actually bridges the short axis at layer 16.
            passes = sorted(x-cx+70 for _,kind,x,y,u,v in
                            h2s.extrusions(tmp/f'plate_{i}.gcode',3.2,3.2)
                            if kind=='Bridge' and abs(u-x)<.01 and min(y,v)<cy+24.7
                            and max(y,v)>cy+40.7 and 25<x-cx<57)
            assert passes and passes[0]<97 and passes[-1]>125 and max(
                b-a for a,b in zip(passes,passes[1:]))<.55,(label,passes)
    (HERE/f'test/print-{printer}-validation.json').write_text(json.dumps({'printer':PRINTERS[printer],'plates':checks,'checks':['exported meshes match project','all plates sliced without warnings or generated supports','both lids bridge the 16 mm USB pocket','all four catch roofs span between their side cheeks'],'physical_fit':'pending'},indent=2)+'\n')
    debug=Path.home()/'.cache'/('router-final-'+printer);debug.mkdir(exist_ok=True)
    shutil.copyfile(tmp/'plate_1.gcode',debug/'base.gcode')
    OUT.mkdir(exist_ok=True)
    shutil.copyfile(project,OUT/project.name)


def packs():
    sys.path.insert(0,str(HERE.parent))
    from print_packs import write_packs
    files = {'README.md': (HERE/'printing.md').read_bytes()}
    for i,(label,items) in enumerate(PLATES.items(),1):
        for part,quantity in Counter(part for part,_,_ in items).items():
            source = HERE/'stl'/f'router-heltec-{part}.stl'
            files[f'{i:02} - {label}/{quantity}x {part}.stl'] = source.read_bytes()
    assert len(files)==12
    write_packs(OUT, 'MarikoRouter', files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--printer',choices=PRINTERS)
    parser.add_argument('--packs-only', action='store_true')
    args=parser.parse_args()
    if args.packs_only:
        packs()
        sys.exit(0)
    loc=subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles=Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    for printer in PRINTERS:
        if args.printer and args.printer!=printer:
            continue
        with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as folder:
            build(Path(folder),profiles,printer)
    packs()
