"""Build the linked 37 mm brace or the earlier comparisons on the A1 mini."""
import argparse
import json
import os
import math
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SENSOR = HERE.parents[1]/'current/sensor'
sys.path[:0] = [str(SENSOR/'keyed'), str(SENSOR/'tree-solar')]

from all_plates import MINI, PROFILE, mini_settings, h2s, hp
from check import b, c, move, rot, tm, np, parts, read
import study

LINKED = 'LoRa-linked-A1-mini'
REINFORCED = 'LoRa-reinforced-A1-mini'
NAME = LINKED
# X, Y, LoRa centre from wall, tactile ID
ROWS = {'LoRa-37mm': (90, 90, 37, 3)}
COMPARISON = {'LoRa-39mm': (38, 120, 39, 1), 'LoRa-38mm': (122, 120, 38, 2),
        'LoRa-37mm': (38, 61, 37, 3), 'cable': (122, 61, None, 0)}


def pinch(free, travel):
    # Prescribed movement to check insertion geometry only.
    m = free.copy()
    x, y, _ = m.vertices.T
    root = 103.15 if NAME == LINKED else 105
    t = np.clip((root-y)/(root-89), 0, 1)
    arms = (abs(x)<18.4) | (y<89)
    x[arms] -= (np.sign(x)*travel*t*t*(1.5-.5*t))[arms]
    assert m.is_volume
    return m


def fit(meshes):
    clips = {}
    for label, mesh in meshes.items():
        assert mesh.is_volume and mesh.body_count == 1
        cable = label == 'cable'
        thick = mesh.extents[2] > 5
        # Include only the unchanged features in the comparison to stock.
        jaw = b.box([105, 30, 10], [0, 125, 2]) if cable else b.box([24, 30, 10], [12, 125, 2])
        if thick:
            jaw = b.box([24, 10, 10], [12, 125, 2])
            assert np.isclose(mesh.extents[2], 5.6)
        stock = read('cable-clip' if cable else 'antenna-clip')
        old, new = [tm.boolean.intersection([m, jaw]) for m in (stock, mesh)]
        assert abs(old.volume-new.volume)<.01
        assert abs(b.overlap(old, new)-old.volume)<.01
        free = move(rot(mesh, 180, 1), 0, 0, 85.8)
        clips[label] = pinch(free, .38), pinch(free, 2.27)
        if not cable:
            seated = clips[label][0]
            for x, y in ((20, c.RADIO_FACE+ROWS[label][2]), (c.WIFI_X, c.WHIP_Y)):
                gauge = b.cylinder(14, 80, 87, x, y)
                b.clear(gauge, seated, label+' upright')
                b.blocked(move(gauge, 0, 4, 0), seated, label+' grip')
                # Swing into the open jaw with an imposed spread, as in antenna_clip.py.
                spread = seated.copy()
                u, v, _ = spread.vertices.T
                # Keep the wider roots fixed through the first part of the bend.
                start = y-5 if thick else y-9
                t = np.clip((v-start)/(y+4-start), 0, 1)
                u[:] += (abs(u-x)<11)*np.sign(u-x)*1.3*t*t*(3-2*t)
                assert spread.is_volume
                for angle in range(31):
                    shaft = move(rot(b.cylinder(14, 0, 80), -angle, 0), x, y, c.PORT)
                    b.clear(spread, shaft, label+' hinge sweep')

    def check_mount(clip, holder):
        seated, squeezed = clip
        for dz in (-.2, 0, .2):
            b.clear(move(seated, 0, 0, dz), holder, 'seated')
        for dx in (-1, 1):
            post = b.box([26, 10, 5], [dx*30, 94, 83.5])
            assert b.overlap(move(seated, 0, .2, 0), post) > .4
        b.blocked(move(seated, 0, .2, 0), holder, 'both hooks')
        for travel in range(17):
            b.clear(move(squeezed, 0, travel, 0), holder, 'pinched release')

    installed = {k: rot(m, 180) if k=='cable' else m for k,(m,_) in clips.items()}
    for board in ('B14', 'B16'):
        p = parts(board)
        for name, clip in clips.items():
            i = int(name == 'cable')
            shoe = p['Shoe'+str(i)]
            check_mount(clip, rot(shoe, 180) if i else shoe)
        fixed = study.fixtures(board, p)
        del fixed['brace']
        for label, item in fixed.items():
            for name, clip in installed.items():
                # Port 1 is the LoRa whip. Each trial assumes a matching swivel offset.
                hardware = (move(item, 0, ROWS[name][2]-40, 0)
                            if name!='cable' and label=='port1' else item)
                for dz in (-.2,.2):
                    b.clear(move(clip, 0, 0, dz), hardware, label)
        print(board, 'split mount, fittings and lid removal passed', flush=True)

    top = list(study.base_items(p))
    for angle, direction, pair in study.model(p):
        for name, clip in clips.items():
            check_mount(clip, rot(pair[1], 180) if name=='cable' else pair[0])
        for label, item in top:
            placed = study.place(item, angle, direction)
            for clip in installed.values():
                b.clear(move(clip, 0, 0, .2), placed, label)
        print(angle, direction, 'uprights and both cradles passed', flush=True)


def outer_walls(gcode):
    # Studio emits G2/G3 arcs on these jaws. A chord can miss a whole arm.
    x = y = z = 0
    outer = False
    with gcode.open() as lines:
        for line in lines:
            if line.startswith('; Z_HEIGHT:'):
                z = round(float(line.split()[2]), 2)
            if line.startswith('; FEATURE:'):
                outer = line.strip() == '; FEATURE: Outer wall'
            if not line.startswith(('G1 ', 'G2 ', 'G3 ')):
                continue
            p = {k:float(v) for k,v in re.findall(r'([XYIJE])([-0-9.]+)', line.split(';')[0])}
            u, v = x, y
            x, y = p.get('X',x), p.get('Y',y)
            if not outer or not .2<=z<=5.6 or p.get('E',0)<=0:
                continue
            if line.startswith(('G2 ', 'G3 ')):
                cx, cy = u+p.get('I',0), v+p.get('J',0)
                r = math.hypot(u-cx, v-cy)
                a = math.atan2(v-cy, u-cx)
                sign = -1 if line.startswith('G2 ') else 1
                sweep = (math.atan2(y-cy,x-cx)-a) % (sign*math.tau)
                count = math.ceil(abs(sweep)*r/.1)
                for j in range(1, count):
                    angle = a+sweep*j/count
                    xx, yy = cx+r*math.cos(angle), cy+r*math.sin(angle)
                    yield z,u,v,xx,yy
                    u, v = xx, yy
            yield z,u,v,x,y


def paths(gcode, meshes):
    # Probe outer wall centre lines across both noses and both springs.
    walls = list(outer_walls(gcode))
    for label, (px, cy, reach, dots) in ROWS.items():
        cx, my, _ = meshes[label].bounds.mean(axis=0)
        cuts = {}
        stations = [88.1, 94]
        thick = meshes[label].extents[2] > 5
        if reach is not None:
            stations += [c.RADIO_FACE+reach, c.RADIO_FACE+reach+4.1, 107.65]
        if thick:
            stations.extend([c.RADIO_FACE+reach-4, c.WHIP_Y-4, c.WHIP_Y, c.WHIP_Y+4.1])
        if NAME == LINKED:
            stations.extend([102,104.6])
        for z, x, y, u, v in walls:
            for station in stations:
                cut = cy+station-my
                if min(y, v) <= cut < max(y, v):
                    along = x+(cut-y)*(u-x)/(v-y)
                    if abs(along-px) < meshes[label].extents[0]/2+1:
                        cuts.setdefault((z, station), []).append(px-along-cx)
        for layer in range(1, 24):
            z = layer/5
            if layer <= 16:
                a, _, _, d = sorted(cuts[z, 88.1])
                assert a < -18.5 and d > 18.5, (label,z,a,d)
            a, l, r, d = sorted(cuts[z, 94])
            assert min(l-a, d-r) > 2.5, (label,z,a,l,r,d)
            if reach is not None and layer<=20:
                for station, width in zip(stations[2:4], (14.8,12.7)):
                    a, l, r, d = sorted(x for x in cuts[z, station] if x>7)
                    assert abs((r+l)/2-20)<.15 and abs(r-l-width)<.55
                if thick:
                    for station, width in zip(stations[7:9], (14.8,12.7)):
                        a,l,r,d = sorted(x for x in cuts[z, station] if x<0)
                        assert abs((r+l)/2-c.WIFI_X)<.15 and abs(r-l-width)<.55
        if reach is not None:
            layers = 28 if thick else 20
            for layer in range(1, layers+1):
                holes = [x for x in cuts[layer/5,107.65] if abs(x)<6]
                assert len(holes) == (2*dots if layer>layers-3 else 0)
        if thick:
            # At 4 mm behind the shaft centre, each root is 4 mm wide.
            # The Wi-Fi section lies 1.05 mm into the end taper.
            for station, centre, layers in [(stations[5],20,28), (stations[6],c.WIFI_X,26)]:
                for i in range(1,layers+1):
                    a,l,r,d = sorted(x for x in cuts[i/5,station] if abs(x-centre)<11)
                    assert min(l-a,d-r)>3.1, (label,station,i,a,l,r,d)
            print('Both reinforced jaw sections and both mouths passed')
        if NAME == LINKED:
            for i in range(1,24):
                for sign in (-1,1):
                    # The release slot is open at 102, filled across at 104.6.
                    a,l,r,d = sorted(sign*x for x in cuts[i/5,102] if sign*x>0)
                    assert l < 17.4 and r > 18.3
                    a,d = sorted(sign*x for x in cuts[i/5,104.6] if sign*x>0)
                    assert a < 14 and d > 26
            print('Both links and both release slots passed')
        print(label, '16 hook layers and 23 spring layers passed')


def build(tmp):
    meshes = {}
    for label, (_, _, reach, dots) in ROWS.items():
        file = tmp/(label+'.stl')
        options = ['-D', 'part="cable"'] if reach is None else ['-D',f'reach={reach}','-D',f'dots={dots}']
        if NAME == REINFORCED:
            options.extend(['-D','linked=false'])
        if ROWS is COMPARISON:
            options.extend(['-D','reinforced=false'])
        subprocess.run([os.getenv('OPENSCAD','openscad'), '--hardwarnings',
                        '--export-format','binstl',*options,
                        '-o',file,HERE/'retention.scad'], check=True)
        meshes[label] = tm.load_mesh(file)
    loc = subprocess.check_output(['flatpak','info','--show-location',h2s.APP], text=True)
    profiles = Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    presets = mini_settings(profiles)
    hp.PLATES[NAME] = [(str(tmp/k),x,y,0) for k,(x,y,_,_) in ROWS.items()]
    models = hp.layout(NAME, bed=MINI, clearance=10, margin=8)
    project = tmp/(NAME+'.3mf')
    h2s.export_project(tmp, profiles, NAME, PROFILE, models, presets=presets)
    title = 'LoRa reach and cable clip' if ROWS is COMPARISON else 'Reinforced LoRa 37 mm'
    if NAME == LINKED:
        title = 'Linked LoRa 37 mm'
    hp.prepare(project, {title: models}, columns=1, bed=MINI)
    h2s.verify_models(project, profiles, PROFILE, models, presets=presets)
    h2s.slice_project(tmp, NAME)
    result = json.loads((tmp/'result.json').read_text())
    assert result['return_code']==0 and len(result['sliced_plates'])==1
    print(h2s.plate_estimate(result['sliced_plates'][0], NAME, [file.name for file, _ in models]))
    paths(tmp/'plate_1.gcode', meshes)
    fit(meshes)
    shutil.copyfile(project, HERE/project.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    variants = parser.add_mutually_exclusive_group()
    variants.add_argument('--reinforced', action='store_true', help='Rebuild the earlier brace without links')
    variants.add_argument('--offsets', action='store_true', help='Rebuild the earlier three-reach comparison')
    args = parser.parse_args()
    if args.reinforced:
        NAME = REINFORCED
    if args.offsets:
        NAME, ROWS = 'LoRa-fit-A1-mini', COMPARISON
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as work:
        build(Path(work))
