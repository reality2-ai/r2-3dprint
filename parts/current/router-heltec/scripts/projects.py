"""Build the three complete Heltec projects using the same plate numbers."""
import argparse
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
    assert len(models)==len(list((HERE/'stl').glob('*.stl')))==10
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
    for i,(plate,label) in enumerate(zip(result['sliced_plates'],plates,strict=True),1):
        assert plate['id']==i and plate['filament_change_times']==0
        print(i,*h2s.plate_estimate(plate,label,[f.name for f,_ in plates[label]]),flush=True)
        if PLATES[label][0][0].startswith('lid'):
            # Confirm the pocket actually bridges the short axis at layer 11.
            passes = sorted(x-cx+70 for _,kind,x,y,u,v in
                            h2s.extrusions(tmp/f'plate_{i}.gcode',2.2,2.2)
                            if kind=='Bridge' and abs(u-x)<.01 and min(y,v)<cy+25.7
                            and max(y,v)>cy+39.7 and 25<x-cx<53)
            assert passes and passes[0]<97 and passes[-1]>121 and max(
                b-a for a,b in zip(passes,passes[1:]))<.55,(label,passes)
    OUT.mkdir(exist_ok=True)
    shutil.copyfile(project,OUT/project.name)


def packs():
    sys.path.insert(0,str(HERE.parent))
    from print_packs import write_packs
    files = {'README.md': (HERE/'printing.md').read_bytes()}
    for i,(label,items) in enumerate(PLATES.items(),1):
        for part,_,_ in items:
            source = HERE/'stl'/f'router-heltec-{part}.stl'
            files[f'{i:02} - {label}/1x {part}.stl'] = source.read_bytes()
    assert len(files)==11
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
