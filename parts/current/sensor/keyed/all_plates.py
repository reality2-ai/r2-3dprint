"""Build one editable project per printer for the clipped B14 and B16."""
import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import plate_plan as plan
from plates import support, check_forks
from check import HERE, QUICK, b, read, tm
from inlay import check_lugs
import h2s
import h2s_plates as hp

sys.path.insert(0, str(HERE.parent/'tree-solar'))
import print_trial as solar

H2S = (340,320)
MINI = (180,180)
PROFILE = 'keyed-standard'
BASE = (105, 160)
LID = (170, 160)


def a3_plate(tmp, x, y):
    # Only the two catch tips start in mid-air with the solid back down.
    # Bridge the 1.2 mm slot to each tip with a thin web, accessible
    # from outside. Keep the service STL and slide checks free of print aids.
    stem = tmp/'a3-shell'
    shell = tm.load_mesh(b.STL/'a3-pod/a3-shell.stl')
    webs = [b.box([1.1,.48,1.8],[s*21.45,-17.1,10]) for s in (-1,1)]
    for web in webs:
        assert abs(b.overlap(shell,web)-1.1*.48*.6)<.001
    printable = tm.boolean.union([shell,*webs])
    assert printable.is_volume and printable.body_count==1
    assert abs(printable.volume-shell.volume-2*1.1*.48*1.2)<.01
    printable.export(stem.with_suffix('.stl'))
    return [(stem,x-33,y,0), ('a3-pod/a3-floor',x+33,y,0)]


def mini_groups(tmp, stl, integral):
    # Keep all meshes at full scale. Long rails print diagonally, one per run.
    groups = {board: [(tmp/board,90,90,0)] for board in ('B14','B16')}
    groups['white'] = [(QUICK/'stl/lid',90,90,0)]
    groups['clips'] = [
        *[(QUICK/'clip-test/ribbed',x,y,0) for y in (14,39) for x in (30,70,110,150)],
        *[(stl/'key',x,66,0) for x in (30,70,110,150)],
        *[(stl/'keeper',x,154,0) for x in (30,150)],
        (stl/'antenna-clip',90,154,0),
        (stl/'cable-clip',90,105,0)]
    groups['sides'] = [(stl/'side',90,y,0) for y in (47,133)]
    groups['carrier'] = [(stl/'deck',90,90,0)]
    groups['frame'] = [(stl/'upper-frame',90,90,0)]
    for angle in plan.ANGLES:
        groups[f'tilt{angle}'] = [(integral/b.BEAMS[angle],90,90,0)]
    groups['rail'] = [(stl/'panel-rail',90,90,0)]
    for board,count in [('B14',2),('B16',3)]:
        base,frame,*joiners = hp.battery_parts(count,90,90)
        groups['holder'+board[1:]] = [
            (base[0],45,85,0),(frame[0],130,85,90),*[(f,x,145,r) for f,x,_,r in joiners]]
    groups['pod'] = a3_plate(tmp,90,90)
    groups['tree'] = [(integral/'front-inlay',90,90,0)]
    return groups


def mini_settings(profiles):
    machine = h2s.preset(profiles/'machine','Bambu Lab A1 mini 0.4 nozzle')
    machine['curr_bed_type'] = h2s.PLATE
    filament = h2s.preset(profiles/'filament','Generic PETG @BBL A1M')
    process = h2s.preset(profiles/'process','0.20mm Standard @BBL A1M')
    process.update(name='Mariko PETG 0.20 @BBL A1M', inherits=process['name'],
                   curr_bed_type=h2s.PLATE, brim_type='no_brim', enable_support='0',
                   wall_loops='4', top_shell_layers='5', bottom_shell_layers='5',
                   sparse_infill_pattern='gyroid', sparse_infill_density='25%')
    process['from'] = 'user'
    return machine,filament,process


def h2s_groups(tmp, stl, integral):
    groups = {}
    for board, count in [('B14', 2), ('B16', 3)]:
        groups[board] = [
            (tmp/board, *BASE, 0), *hp.battery_parts(count, 255, 156)]
    groups['white'] = [(QUICK/'stl/lid', *LID, 0)]
    groups['clips'] = [
        # Keep all eight small footprints at the rear, away from the door
        # at Y=0. Leave room for separate 10 mm brims around every clip.
        *[(QUICK/'clip-test/ribbed', x, 278, 0) for x in range(37,304,38)],
        (stl/'antenna-clip',210,129,0),
        (stl/'cable-clip',107,129,0)]
    for key, objects in solar.layouts():
        groups.setdefault(key, [])
        for label, mesh, x, y in objects:
            assert mesh.is_volume and mesh.body_count == 1, label
            stem = tmp/label
            mesh.export(stem.with_suffix('.stl'))
            groups[key].append((stem,x,y,0))
    groups['pod'] = a3_plate(tmp,170,160)
    groups['tree'] = [(integral/'front-inlay',170,160,0)]
    return groups


def layout(tmp, mini=False):
    for board in ('B14','B16'):
        support(read(board), [-1, 1]).export(tmp/(board+'.stl'))
    arrange = mini_groups if mini else h2s_groups
    groups = arrange(tmp, HERE/'stl', HERE.parent/'integral/stl')
    limits = dict(bed=MINI,margin=1,clearance=5) if mini else {}
    plates = {}
    labels = plan.MINI if mini else plan.H2S
    assert groups.keys() == labels.keys(), groups.keys() ^ labels.keys()
    assert len(set(labels.values())) == len(labels)
    for i,(role,key) in enumerate(labels.items(),1):
        items = groups[role]
        hp.PLATES[key] = [(str(stem),x,y,r) for stem,x,y,r in items]
        spacing = dict(clearance=16) if role in plan.UPRIGHTS or role in plan.PANELS else limits
        if not mini and role == 'clips':
            spacing = dict(clearance=22, margin=12)
        # Unique names also distinguish otherwise identical gasket joiners.
        plates[key] = [(Path(f'{i:02}-{f.name}'),m) for f,m in hp.layout(key,**spacing)]
    return plates


def overrides(file, mini=False):
    bridge_speed = '30' if mini else '30,30,30'
    if not mini:
        role = file.stem.split('-',2)[2]
        if role in plan.PANELS:
            return dict(brim_type='outer_only', brim_width='8')
        if int(file.stem.split('-',1)[0]) == plan.numbers(plan.H2S)['clips']:
            # Sixty 0.2 mm layers cover even the tallest clip. Let Studio
            # lay solid fill without an incompatible sparse pattern override.
            return dict(wall_loops='5', top_shell_layers='60',
                        brim_type='outer_only', brim_width='10', brim_object_gap='0.05')
    if file.stem.endswith(('-B14','-B16')):
        return dict(top_shell_layers='90', bridge_angle='0', bridge_speed=bridge_speed)
    if file.stem.endswith('-lid'):
        return dict(bridge_angle='17', bridge_speed=bridge_speed)
    if file.stem.endswith('-front-inlay'):
        return dict(brim_type='no_brim', wall_generator='arachne', wall_loops='5',
                    top_shell_layers='6',bottom_shell_layers='6')
    return {}


def build(tmp, output, mini=False, slice_check=False):
    loc = subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles = Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    bed = MINI if mini else H2S
    name = 'MarikoNode-A1-mini' if mini else 'MarikoNode-H2S'
    presets = mini_settings(profiles) if mini else h2s.settings(profiles, PROFILE)
    project = tmp/(name+'.3mf')
    plates = layout(tmp, mini)
    columns = math.ceil(math.sqrt(len(plates)))
    models = [pair for group in plates.values() for pair in group]
    h2s.export_project(tmp,profiles,name,PROFILE,models,presets=presets)
    hp.prepare(project,plates,columns=columns,bed=bed,settings_for=lambda f: overrides(f,mini))
    for i,group in enumerate(plates.values()):
        for _,mesh in group:
            mesh.apply_translation(hp.origin(i,columns,bed))
    if not mini:
        solar.fine_lips(project,models)
    h2s.verify_models(project,profiles,PROFILE,models,presets=presets)
    with ZipFile(project) as archive:
        config = ET.fromstring(archive.read('Metadata/model_settings.config'))
        by_id = {obj.get('id'): obj for obj in config.findall('object')}
        for plate,(label,objects) in zip(config.findall('plate'),plates.items(),strict=True):
            assert plate.find("metadata[@key='plater_name']").get('value') == label
            for inst,(file,_) in zip(plate.findall('model_instance'),objects,strict=True):
                oid = inst.find("metadata[@key='object_id']").get('value')
                attrs = {m.get('key'):m.get('value') for m in by_id.pop(oid).findall('metadata')}
                assert attrs['name']==file.name
                assert overrides(file,mini).items() <= attrs.items()
        assert not by_id
    if not mini:
        solar.reinforce_feet(project,models)
    if slice_check:
        h2s.slice_project(tmp,name)
        check(tmp,plates,mini)
    shutil.copyfile(project,output/project.name)
    print(name,len(plates),'plates',len(models),'objects')


def check_pulse(gcode, mini):
    """The 0.6 mm pulse recess should trace both tips on three 0.2 mm layers."""
    cx,cy = (57,90) if mini else (137,160)
    row = cy-19.25+42
    paths = {}
    for z,feature,_,_,x,y in h2s.extrusions(gcode,13.4,14.4):
        if feature=='Outer wall' and abs(x-cx)<12 and abs(y-row)<6:
            paths.setdefault(z,[]).append((x-cx,y-row))
    assert set(paths)=={13.8,14,14.2}, paths.keys()
    for points in paths.values():
        xs,ys=zip(*points)
        assert min(xs)<-9 and max(xs)>9 and min(ys)<-3 and max(ys)>4


def check_catch_webs(gcode, mini):
    """Check both external print aids on every layer of the 1.2 mm slot."""
    cx,cy = (57,90) if mini else (137,160)
    # The bed centres the sleeve bounds. The CAD origin is 19.25 mm below that.
    row = cy-19.25-17.1
    found = set()
    for z,_,x,y,u,v in h2s.extrusions(gcode,9.6,10.6):
        if max(abs(y-row),abs(v-row)) > .24:
            continue
        for side in (-1,1):
            centre = cx + side*21.45
            if min(x,u) < centre-.2 and max(x,u) > centre+.2:
                found.add((side,z))
    assert found == {(side,i/5) for side in (-1,1) for i in range(48,54)}


def check_warning_paths(gcode, base):
    """Check the recessed outer-wall paths for every printed character."""
    # The case bounding box is centred at X -15. The label is at X -10.
    cx = base[0]+5
    rows = ('SENSOR ONLY', 'NO ETHERNET', 'NO PoE')
    levels = {(i,j): set() for i,row in enumerate(rows)
              for j,c in enumerate(row) if c != ' '}
    for z,kind,x,y,u,v in h2s.extrusions(gcode,36.5,50.4):
        if kind != 'Outer wall':
            continue
        # Centreline is half the extrusion width (0.42) inside the surface.
        surface = base[1]-78+(69.8-z)*.01309+.21
        if min(y,v)<surface+.5 or max(y,v)>surface+.7:
            continue
        i = round((48.2-z)/4.8)
        if not 0<=i<len(rows) or abs(z-(48.2-i*4.8))>1.9:
            continue
        for j,c in enumerate(rows[i]):
            centre = cx+3*(j-(len(rows[i])-1)/2)
            if c!=' ' and abs((x+u)/2-centre)<1.5:
                levels[i,j].add(z)
    for (i,j),layers in levels.items():
        # Allow for transitions at the rounded tips and the lowercase o.
        assert len(layers)>=(9 if rows[i][j]=='o' else 14), (rows[i],j,layers)


def check(tmp,plates,mini):
    base = (90,90) if mini else BASE
    result = json.loads((tmp/'result.json').read_text())
    assert result['return_code']==0, result['error_string']
    labels = plan.MINI if mini else plan.H2S
    for i,((role,key),plate) in enumerate(zip(labels.items(),result['sliced_plates'],strict=True),1):
        group = plates[key]
        assert plate['id']==i and plate['filament_change_times']==0
        print(i,*h2s.plate_estimate(plate,key,[file.name for file,_ in group]),flush=True)
        gcode = tmp/f'plate_{i}.gcode'
        if role in ('B14','B16'):
            h2s.check_stop_paths(gcode,base)
        if any(f == 'case/gasket-joiner' for f,*_ in hp.PLATES[key]):
            hp.check_joiners(gcode,key)
            hp.check_usb_pocket(gcode,key)
            hp.check_copper_exits(gcode,key)
        if role=='B16':
            check_warning_paths(gcode, base)
        if role=='white':
            h2s.check_logo_paths(gcode,(90,90) if mini else LID,outline=True)
        if any(Path(f).name == 'key' for f,*_ in hp.PLATES[key]):
            check_forks(gcode,[(Path(f),x,y,r) for f,x,y,r in hp.PLATES[key]])
        if role=='pod':
            check_catch_webs(gcode,mini)
            check_pulse(gcode,mini)
        if role=='tree':
            check_lugs(gcode,(90,90) if mini else (170,160))
    if not mini:
        solar.check_solar(tmp)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--slice-check',action='store_true',help='Also run local toolpath checks')
    parser.add_argument('--printer', choices=('h2s', 'mini'), help='Build only H2S or A1 mini')
    args = parser.parse_args()
    for printer, mini in [('h2s', False), ('mini', True)]:
        if args.printer and args.printer != printer:
            continue
        with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
            build(Path(tmp), HERE.parents[3], mini, args.slice_check)
