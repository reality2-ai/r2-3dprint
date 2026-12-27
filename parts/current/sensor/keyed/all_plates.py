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
from plates import check_forks
from check import HERE, QUICK, b, read, tm
from inlay import check_lugs
from antenna_clip import check_slice as check_antenna_paths
from cable_clip import check_slice as check_cable_paths
import h2s
import h2s_plates as hp

sys.path.insert(0, str(HERE.parent/'tree-solar'))
import print_trial as solar

from printer_profiles import BEDS, PROFILE, REINFORCED_CLIP, petg_settings

# Compatibility with the independent A1 mini retention study.
MINI = BEDS['mini']


def mini_settings(profiles):
    return petg_settings(profiles, 'mini')


NAMES = {'h2s': 'MarikoNode-H2S', 'a1': 'MarikoNode-A1', 'mini': 'MarikoNode-A1-mini'}
BASES = {'h2s': (105,160), 'a1': (86,128), 'mini': (90,90)}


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
    groups = {board: [(tmp/board,90,90,0)] for board in ('B14','B16')}
    groups['white'] = [(QUICK/'stl/lid',90,90,0)]
    # Keep the two long clips clear of the edges. Nearby outer brims
    # may join on this bed, but none should reach another part.
    groups['clips'] = [
        *[(QUICK/'clip-test/ribbed',x,y,0) for y in (128,162) for x in (24,68,112,156)],
        (stl/'antenna-clip',141.5,89,0),
        (stl/'cable-clip',54,89,0)]
    add_solar(groups, tmp, 'mini')
    for board,count in [('B14',2),('B16',3)]:
        base,frame,*joiners = hp.battery_parts(count,90,90)
        groups['holder'+board[1:]] = [
            (base[0],45,85,0),(frame[0],130,85,90),*[(f,x,145,r) for f,x,_,r in joiners]]
    groups['pod'] = a3_plate(tmp,90,90)
    groups['tree'] = [(integral/'front-inlay',90,90,0)]
    return groups


def cradle_groups(tmp, stl, integral, printer):
    a1 = printer == 'a1'
    centre = tuple(v/2 for v in BEDS[printer])
    groups = {}
    for board, count in [('B14', 2), ('B16', 3)]:
        holder = (214,128) if a1 else (255,156)
        groups[board] = [(tmp/board, *BASES[printer], 0), *hp.battery_parts(count, *holder)]
    groups['white'] = [(QUICK/'stl/lid', *centre, 0)]
    # Keep the small lid clips at the rear, leaving 10 mm around each brim.
    if a1:
        clips = [(x,y) for y in (190,230) for x in (32,82,132,182)]
        antenna, cable = (151,65), (56,65)
    else:
        clips = [(x,278) for x in range(37,304,38)]
        antenna, cable = (210,129), (107,129)
    groups['clips'] = [
        *[(QUICK/'clip-test/ribbed',x,y,0) for x,y in clips],
        (stl/'antenna-clip',*antenna,0), (stl/'cable-clip',*cable,0)]
    add_solar(groups, tmp, printer)
    groups['pod'] = a3_plate(tmp,*centre)
    groups['tree'] = [(integral/'front-inlay',*centre,0)]
    return groups


def add_solar(groups, tmp, printer):
    for key, objects in solar.layouts(printer):
        groups.setdefault(key, [])
        for label, mesh, x, y in objects:
            assert mesh.is_volume and mesh.body_count == 1, label
            stem = tmp/label
            mesh.export(stem.with_suffix('.stl'))
            turn = solar.MINI_TURNS.get(label, 0) if printer == 'mini' else 0
            groups[key].append((stem,x,y,turn))


def layout(tmp, printer='h2s'):
    for board in ('B14','B16'):
        solar.supported_case(read(board)).export(tmp/(board+'.stl'))
    args = (tmp, HERE/'stl', HERE.parent/'integral/stl')
    mini = printer == 'mini'
    groups = mini_groups(*args) if mini else cradle_groups(*args, printer)
    plates = {}
    labels = plan.PROJECTS[printer]
    assert groups.keys() == labels.keys(), groups.keys() ^ labels.keys()
    assert len(set(labels.values())) == len(labels)
    for i,(role,key) in enumerate(labels.items(),1):
        items = groups[role]
        hp.PLATES[key] = [(str(stem),x,y,r) for stem,x,y,r in items]
        spacing = dict(margin=1,clearance=5) if mini else {}
        if role in plan.UPRIGHTS or role in plan.PANELS or role in plan.MINI_UPRIGHTS:
            # The A1 has 8.75 mm per end beyond the 238.5 mm P105 cradle.
            spacing = dict(clearance=11, margin=5.5) if mini else dict(clearance=16, margin=8.5)
        if role == 'clips':
            spacing = dict(clearance=11, margin=10) if mini else dict(clearance=22, margin=12)
        # Unique names also distinguish otherwise identical gasket joiners.
        plates[key] = [(Path(f'{i:02}-{f.name}'),m) for f,m in hp.layout(key,bed=BEDS[printer],**spacing)]
    return plates


def overrides(file, printer='h2s'):
    bridge_speed = '30,30,30' if printer == 'h2s' else '30'
    role = file.stem.split('-',2)[2]
    # Two walls let the short transverse bridges span the fork crowns.
    walls = {'wall_loops':'2'} if printer != 'h2s' else {}
    if printer == 'h2s' and (role in plan.PANELS or role.startswith(('Side-', 'Rear-exit-'))):
        # ASA trial: hold the solid joints down with a closer, wider brim.
        return dict(brim_type='outer_only', brim_width='8', brim_object_gap='0.05')
    if role in plan.PANELS:
        return dict(brim_type='outer_only', brim_width='8', **walls)
    if role.startswith(('Side-', 'Rear-exit-')):
        if printer == 'mini':
            walls.update(brim_type='outer_only', brim_width='5', brim_object_gap='0.05')
        return walls
    if int(file.stem.split('-',1)[0]) == plan.numbers(plan.PROJECTS[printer])['clips']:
        return REINFORCED_CLIP.copy()
    if file.stem.endswith(('-B14','-B16')):
        return dict(top_shell_layers='8', bridge_angle='0', bridge_speed=bridge_speed)
    if file.stem.endswith('-lid'):
        return dict(bridge_angle='17', bridge_speed=bridge_speed)
    if file.stem.endswith('-front-inlay'):
        return dict(brim_type='no_brim', wall_generator='arachne', wall_loops='5',
                    top_shell_layers='6',bottom_shell_layers='6')
    return {}


def build(tmp, output, printer='h2s', slice_check=False):
    loc = subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles = Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    bed, name = BEDS[printer], NAMES[printer]
    presets = h2s.settings(profiles, PROFILE) if printer == 'h2s' else petg_settings(profiles, printer)
    # Closer attachment for every enabled brim in all three sensor projects.
    presets[2]['brim_object_gap'] = '0.05'
    project = tmp/(name+'.3mf')
    plates = layout(tmp, printer)
    columns = math.ceil(math.sqrt(len(plates)))
    models = [pair for group in plates.values() for pair in group]
    h2s.export_project(tmp,profiles,name,PROFILE,models,presets=presets)
    hp.prepare(project,plates,columns=columns,bed=bed,settings_for=lambda f: overrides(f,printer))
    for i,group in enumerate(plates.values()):
        for _,mesh in group:
            mesh.apply_translation(hp.origin(i,columns,bed))
    if printer != 'mini':
        solar.fine_lips(project,models,printer)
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
                assert overrides(file,printer).items() <= attrs.items()
        assert not by_id
    solar.reinforce_joints(project,models,printer)
    if slice_check:
        h2s.slice_project(tmp,name)
        check(tmp,plates,printer)
    shutil.copyfile(project,output/project.name)
    print(name,len(plates),'plates',len(models),'objects')


def check_pulse(gcode, centre):
    """The 0.6 mm pulse recess should trace both tips on three 0.2 mm layers."""
    cx,cy = centre[0]-33, centre[1]
    row = cy-18.25+42
    paths = {}
    for z,feature,_,_,x,y in h2s.extrusions(gcode,13.4,14.4):
        if feature=='Outer wall' and abs(x-cx)<12 and abs(y-row)<6:
            paths.setdefault(z,[]).append((x-cx,y-row))
    assert set(paths)=={13.8,14,14.2}, paths.keys()
    for points in paths.values():
        xs,ys=zip(*points)
        assert min(xs)<-9 and max(xs)>9 and min(ys)<-3 and max(ys)>4


def check_catch_webs(gcode, centre):
    """Check both external print aids on every layer of the 1.2 mm slot."""
    cx,cy = centre[0]-33, centre[1]
    # The bed centres the sleeve bounds. The CAD origin is 18.25 mm below that.
    row = cy-18.25-17.1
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


def check(tmp,plates,printer):
    base = BASES[printer]
    centre = tuple(v/2 for v in BEDS[printer])
    result = json.loads((tmp/'result.json').read_text())
    assert result['return_code']==0, result['error_string']
    labels = plan.PROJECTS[printer]
    for i,((role,key),plate) in enumerate(zip(labels.items(),result['sliced_plates'],strict=True),1):
        group = plates[key]
        assert plate['id']==i and plate['filament_change_times']==0
        print(i,*h2s.plate_estimate(plate,key,[file.name for file,_ in group]),flush=True)
        gcode = tmp/f'plate_{i}.gcode'
        if role in ('B14','B16'):
            h2s.check_stop_paths(gcode,base)
            solar.check_solid_joints(gcode,shells=base)
            solar.check_socket_roofs(gcode,base)
            solar.check_socket_wall_paths(gcode,base)
        if any(f == 'case/gasket-joiner' for f,*_ in hp.PLATES[key]):
            hp.check_joiners(gcode,key)
            hp.check_usb_pocket(gcode,key)
            hp.check_copper_exits(gcode,key)
        if role=='B16':
            check_warning_paths(gcode, base)
        if role=='white':
            h2s.check_logo_paths(gcode,centre,outline=True)
        if any(Path(f).name == 'key' for f,*_ in hp.PLATES[key]):
            check_forks(gcode,[(Path(f),x,y,r) for f,x,y,r in hp.PLATES[key]])
        if role=='clips':
            (x,y), = [(x,y) for stem,x,y,_ in hp.PLATES[key] if Path(stem).name=='antenna-clip']
            check_antenna_paths(gcode,y,x)
            (x,y), = [(x,y) for stem,x,y,_ in hp.PLATES[key] if Path(stem).name=='cable-clip']
            check_cable_paths(gcode,x,y)
        if role=='pod':
            check_catch_webs(gcode,centre)
            check_pulse(gcode,centre)
        if role=='tree':
            check_lugs(gcode,centre)
    solar.check_solar(tmp,printer)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--slice-check',action='store_true',help='Also run local toolpath checks')
    parser.add_argument('--printer', choices=plan.PROJECTS, help='Build only this printer')
    args = parser.parse_args()
    for printer in plan.PROJECTS:
        if args.printer and args.printer != printer:
            continue
        with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
            build(Path(tmp), HERE.parents[3]/'sensor', printer, args.slice_check)
