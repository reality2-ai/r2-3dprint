"""Build a single selectable H2S project for the clipped B14 and B16."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from plates import support, check_forks
from check import HERE, QUICK, b, read
from inlay import check_lugs
import h2s
import h2s_plates as hp

NAME = 'MarikoNode-Clipped-H2S'
PROFILE = 'keyed-standard'
COLUMNS = 4
BASE = (105, 160)
LID = (170, 160)


def layout(tmp):
    stl = HERE/'stl'
    integral = HERE.parent/'integral/stl'
    groups = {}
    for board, count in [('B14', 2), ('B16', 3)]:
        support(read(board), [-1, 1]).export(tmp/(board+'.stl'))
        groups[f'{board} case + {count} cells'] = [
            (tmp/board, *BASE, 0), *hp.battery_parts(count, 255, 156)]
    groups['Common - lid + 8 clips'] = [
        (QUICK/'stl/lid', *LID, 0),
        *[(QUICK/'clip-test/ribbed', 95+50*i, y, 0) for i in range(4) for y in (34, 286)]]
    groups['Common - tall mount'] = [
        (stl/'deck', 99, 130, 90), (stl/'side', 260, 72, 0), (stl/'side', 260, 168, 0),
        *[(stl/'key', 91+42*i, 256, 0) for i in range(4)]]
    groups['Common - upper frame'] = [
        (stl/'upper-frame', 170, 160, 0), *[(stl/'keeper', x, 160, 0) for x in (50, 290)]]
    for angle in (15, 25, 45):
        groups[f'Tilt - {angle} degrees'] = [
            (integral/b.BEAMS[angle], x, 160, 45 if angle == 45 else 90) for x in (86, 254)]
    groups['Panel - Voltaic P105'] = [(stl/'panel-rail',170,y,-45) for y in (115,205)]
    groups['Panel - DFRobot FIT0600'] = [(stl/'fit0600-rf',170,115,0),(stl/'fit0600-usb',170,205,0)]
    groups['Optional - B16 A2 pod'] = hp.PLATES['B16-A2-pod']
    groups['Optional - front tree'] = [(integral/'front-inlay',170,160,0)]
    plates = {}
    for i,(key,items) in enumerate(groups.items(),1):
        hp.PLATES[key] = [(str(stem),x,y,r) for stem,x,y,r in items]
        # Unique names also distinguish otherwise identical gasket joiners.
        plates[key] = [(Path(f'{i:02}-{f.name}'),m) for f,m in hp.layout(key)]
    return plates


def overrides(file):
    if file.stem.endswith(('-B14','-B16')):
        return dict(top_shell_layers='90', bridge_angle='0', bridge_speed='30,30,30')
    if file.stem.endswith('-lid'):
        return dict(bridge_angle='17', bridge_speed='30,30,30')
    if file.stem.endswith('-front-inlay'):
        return dict(brim_type='no_brim', wall_generator='arachne', wall_loops='5',
                    top_shell_layers='6',bottom_shell_layers='6')
    return {}


def build(tmp):
    loc = subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles = Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    project = tmp/(NAME+'.3mf')
    plates = layout(tmp)
    models = [pair for group in plates.values() for pair in group]
    h2s.export_project(tmp,profiles,NAME,PROFILE,models)
    hp.prepare(project,plates,columns=COLUMNS,settings_for=overrides)
    for i,group in enumerate(plates.values()):
        for _,mesh in group:
            mesh.apply_translation(hp.origin(i,COLUMNS))
    h2s.verify_models(project,profiles,PROFILE,models)
    h2s.slice_project(tmp,NAME)
    check(tmp,plates)
    shutil.copyfile(project,HERE/project.name)


def check(tmp,plates):
    result = json.loads((tmp/'result.json').read_text())
    assert result['return_code']==0, result['error_string']
    for i,((key,group),plate) in enumerate(zip(plates.items(),result['sliced_plates'],strict=True),1):
        assert plate['id']==i and plate['filament_change_times']==0
        print(i,*h2s.plate_estimate(plate,key,[file.name for file,_ in group]),flush=True)
        gcode = tmp/f'plate_{i}.gcode'
        if i in (1,2):
            h2s.check_stop_paths(gcode,BASE)
            hp.check_joiners(gcode,key)
            hp.check_copper_exits(gcode,key)
        if i==3:
            h2s.check_logo_paths(gcode,LID,outline=True)
        if i==4:
            check_forks(gcode,[(Path(f),x,y,r) for f,x,y,r in hp.PLATES[key]])
        if i==12:
            check_lugs(gcode)


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        build(Path(tmp))
