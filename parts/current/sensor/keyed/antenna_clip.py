"""Flat-print retrofit for the raised clipped solar mount. Dimensions in mm."""
import argparse
import os
import math
import re
from pathlib import Path
import shutil
import subprocess
import tempfile

from check import HERE, b, c, np, tm, move, rot, read, parts, fittings, panel_fit, p105
from service_check import LIFT, TRAVEL
from fit0600 import rails
import h2s
import h2s_plates as hp

NAME = 'Antenna-clip-H2S'
STEM = 'antenna-clip'


def relaxed():
    return move(rot(read(STEM), 180, 1), 0, 0, 85.8)


def pinch(clip, travel, root=99.25):
    # Imposed cantilever motion for interference checks, not a force model.
    result = clip.copy()
    x,y,_ = result.vertices.T
    tongue = ((abs(x)<18.4) | (y<89)) & (y<root)
    t = np.clip((root-y)/(root-89),0,1)
    x[tongue] -= np.sign(x[tongue])*travel*(t*t*(1.5-.5*t))[tongue]
    assert result.is_volume
    return result


def fitted():
    # Preload the two return ramps against the inside corners of the posts.
    return pinch(relaxed(), .42)


def section(board, shoe):
    """Closed horizontal sections through the upright, grip and whip(s)."""
    yield 'Brace',fitted(),'e59724'
    yield 'Posts',tm.boolean.intersection([shoe,b.box([110,40,10],[0,95,80.35])]),'337773'
    for name in (['LoRa'] if board=='B14' else ['LoRa','WiFi']):
        shaft=c.radio_port(b.antenna(name,2.4)[1], name)
        yield name,tm.boolean.intersection([shaft,b.box([96,90,14],[0,105,81.8])]),'253642'


def mount_check(clip, shoe, *, snug=False):
    # Both returns must seat. Check restraint with the clip at mid height.
    for axis in np.eye(3):
        for sign in (-1,1):
            b.blocked(move(clip, *(axis*sign)), shoe, 'mount stop')
    # Approximate the two cams pinched during insertion. Only the inner
    # tongues move. The bearing pads remain rigid against the two posts.
    if snug:
        free = relaxed()
        # Only the two rear ramps should spring against the 34 mm gap.
        for side in (-1,1):
            post = b.box([26,10,5],[30*side,94,83.5])
            assert b.overlap(free,post) > .15
            b.clear(clip,post,'seated hook')
            # Moving in either direction must immediately load the joint.
            for axis in np.eye(3)[:2]:
                assert b.overlap(move(clip,*(axis*.1*side)),shoe) > .01
            assert b.overlap(move(clip,0,0,side*.3),shoe) > .01
        pinched = pinch(free,2.27)
    else:
        pinched = pinch(clip,1.2,root=99.55)
    for travel in range(17):
        b.clear(move(pinched,0,travel,0), shoe, 'pinched insertion')
    for down in ((-.2,0,.2) if snug else (0,.6)):
        b.clear(move(clip,0,0,-down),shoe,'seated brace')


def check():
    clip = fitted()
    assert abs(clip.extents[2]-5.6)<.001
    jaw = clip.vertices[clip.vertices[:,1] > 117.5, 2]
    assert np.isclose(np.ptp(jaw), 4)  # Both cradles stay at 20 layers.
    # The common crossbar behind the Wi-Fi grip must stay full depth.
    b.filled(clip,b.box([1,2.5,5.58],[c.WIFI_X,106.13,83]),'jaw backing')
    mount_check(clip,parts('B16',legacy=True)['Shoe0'],snug=True)
    # A hard 14 mm cylinder must seat, but cannot pass the relaxed mouth.
    for x in (20, c.WIFI_X):
        gauge = b.cylinder(14,80,87,x,c.WHIP_Y)
        b.clear(gauge,clip,'14 mm grip')
        b.blocked(move(gauge,0,4,0),clip,'jaw capture')
    # Sweep a nominal whip in from the open side, with its hinge at Z49.5.
    # Impose jaw spread for a clearance check only. This is not a force model.
    spread=clip.copy()
    x,y,_=spread.vertices.T
    t=np.clip((y-(c.WHIP_Y-5))/9,0,1)
    for cx in (20,c.WIFI_X):
        x[:] += (abs(x-cx)<11)*np.sign(x-cx)*1.6*t*t*(3-2*t)
    assert spread.is_volume
    for cx in (20,c.WIFI_X):
        for angle in range(31):
            gauge=move(rot(b.cylinder(14,0,80),-angle,0),cx,c.WHIP_Y,c.PORT)
            b.clear(spread,gauge,'whip swing')
    low = move(clip,0,0,-.2)
    for board in ('B14','B16'):
        p = parts(board,legacy=True)
        for name,m in [*p.items(),*enumerate(fittings(board))]:
            for brace in (clip,low,move(clip,0,0,.2)):
                b.clear(brace,m,'installed '+str(name))
        for name in ('Clip03','Clip13'):
            catch = p[name]
            sweep = tm.util.concatenate([catch,move(catch,0,15,0)]).convex_hull
            b.clear(low,sweep,'lid latch access')
        # The worst vertical position is resting against the lower shoulder.
        # Include the full lifted lid and 0.5 mm handling allowance.
        lo,hi = move(p['Lid'],0,0,LIFT).bounds.copy()
        hi[0] += TRAVEL
        b.clear(low,b.box(hi-lo+1,(lo+hi)/2),'lid withdrawal')
        print(board,'installed and lid sweep passed',flush=True)
    # Both boards share all the solar geometry. Bound the full insertion
    # path from the antenna end, with whips folded out of the way.
    lo,hi=relaxed().bounds.copy()
    lo[2]-=.2
    hi[2]+=.2
    hi[1]+=16
    path=b.box(hi-lo,(hi+lo)/2)
    panels=[p105.rim(),p105.junction(),*rails(),b.box([280,150,2],[47,0,23.5])]
    for angle in (15,25,45):
        for heading in (-90,0,90):
            for name,m in parts('B16',angle,heading,legacy=True).items():
                if name.startswith(('Riser','Rail','Frame','Carrier','Keeper')):
                    b.clear(m,path,'solar hardware vs brace')
            for m in panels:
                b.clear(panel_fit(m,angle,heading),path,'panel vs brace')
    print('Both panels, three tilts and three directions passed',flush=True)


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


def check_slice(gcode, clip_y, clip_x=170):
    # Turn the slicer's X coordinates back into installed coordinates.
    centre=read(STEM).bounds.mean(axis=0)
    paths={}
    for z,x,y,u,v in outer_walls(gcode):
        for station in (88.1,94,100.5,102,c.WHIP_Y-4,c.WHIP_Y,c.WHIP_Y+4.7):
            cut=clip_y+station-centre[1]
            if min(y,v)<=cut<max(y,v):
                along=x+(cut-y)*(u-x)/(v-y)
                if abs(along-clip_x) < 34:
                    paths.setdefault((station,z),[]).append(clip_x-along-centre[0])
    for i in range(1,29):
        for x in (20,c.WIFI_X):
            a,l,r,d = sorted(v for v in paths[c.WHIP_Y-4,i/5] if abs(v-x)<11)
            assert min(l-a,d-r)>3.1
    for i in range(1,24):
        z=round(.2*i,2)
        # Noses run 16 layers, mount 23, jaws 20.
        if i<=16:
            a,_,_,d=sorted(paths[88.1,z])
            assert a < -17.7 and d > 17.7
        a,l,r,d=sorted(paths[94,z])
        assert min(l-a,d-r)>2.3
        for sign in (-1,1):
            for station in (100.5,102):
                a,d = sorted(sign*x for x in paths[station,z] if sign*x>0)
                assert a < 14 and d > 25
        if i>20:
            continue
        for station in (c.WHIP_Y,c.WHIP_Y+4.7):
            cuts=sorted(paths[station,z])
            assert len(cuts)==8
            for offset in (0,4):
                gap=cuts[offset+2]-cuts[offset+1]
                assert (14.5<gap<15.3 if station==c.WHIP_Y else 11.8<gap<12.6)


def mini_reprint(work,profiles):
    """Single brace in the same material and orientation as the A1 mini project."""
    import json
    from printer_profiles import BEDS, PROFILE, REINFORCED_CLIP, petg_settings
    name='Antenna-clip-A1-mini'
    presets=petg_settings(profiles,'mini')
    presets[2].update(REINFORCED_CLIP, name='Mariko reinforced clip 0.20 @BBL A1M',
                      initial_layer_speed=['20'],initial_layer_infill_speed=['30'])
    hp.PLATES[name]=[(str(HERE/'stl'/STEM),90,90,0)]
    models=hp.layout(name,bed=BEDS['mini'])
    project=work/(name+'.3mf')
    h2s.export_project(work,profiles,name,PROFILE,models,presets=presets)
    hp.prepare(project,{'Reinforced 37 mm - 10 mm brim':models},columns=1,bed=BEDS['mini'])
    h2s.verify_models(project,profiles,PROFILE,models,presets=presets)
    h2s.slice_project(work,name)
    result=json.loads((work/'result.json').read_text())
    assert result['return_code']==0
    plate,=result['sliced_plates']
    print(h2s.plate_estimate(plate,name,[file.name for file,_ in models]))
    gcode=work/'plate_1.gcode'
    check_slice(gcode,90,90)
    brim=[]
    passes=[]
    for _,kind,x,y,u,v in h2s.extrusions(gcode,.2,5.6):
        assert kind!='Sparse infill'
        if kind=='Brim':
            brim.extend([(x,y),(u,v)])
            # Cross the exterior brim next to the left jaw.
            if min(y,v)<=98<max(y,v):
                at=x+(u-x)*(98-y)/(v-y)
                if at<models[0][1].bounds[0,0]:
                    passes.append(at)
    # Check all four sides of the centred part, allowing for bead width.
    edges=np.array([np.min(brim,axis=0),np.max(brim,axis=0)])
    growth=(edges-models[0][1].bounds[:,:2])*[[-1],[1]]
    # Studio overlaps adjacent 0.5 mm beads. Use the same centreline
    # reach check as the full reinforced plate, plus a count of all 20 passes.
    assert np.all(growth>8.5) and np.all(growth<10.5), growth
    assert len(passes)==20 and max(np.diff(sorted(passes)))<.55, passes
    print('Outer brim reach in mm',growth.round(2))
    shutil.copyfile(project,HERE/'upgrades'/project.name)


def build(work, with_sides=False):
    path=HERE/'stl'/STEM
    subprocess.run([os.getenv('OPENSCAD','openscad'),'--hardwarnings','--export-format',
                    'binstl','-o',path.with_suffix('.stl'),HERE/'antenna_clip.scad'],check=True)
    check()
    loc=subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles=Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    name = 'Antenna-clip-and-tall-sides-H2S' if with_sides else NAME
    clip_y = 214 if with_sides else 160
    hp.PLATES[name] = [(str(path),170,clip_y,0)]
    if with_sides:
        # Same tall side twice. Turn the second part around during assembly.
        # Weld coincident points before the two translations. Otherwise
        # binary STL rounding collapses micro-edges on just one copy.
        side=read('side')
        volume=side.volume
        side.merge_vertices(digits_vertex=4)
        side.update_faces(side.nondegenerate_faces())
        side.update_faces(side.unique_faces())
        assert side.is_volume and side.body_count==1 and abs(volume-side.volume)<.001
        side.export(work/'side.stl')
        hp.PLATES[name].extend((str(work/'side'),x,132,0) for x in (111,229))
    hp.build(work,name,profiles,False,profile_override='keyed-standard')
    check_slice(work/name/'plate_1.gcode',clip_y)
    project=name+'.3mf'
    shutil.copyfile(work/name/project,HERE/'upgrades'/project)
    if not with_sides:
        mini_reprint(work,profiles)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--with-sides', action='store_true',
                        help='Include both tall lid-clearance uprights on the clip plate')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        build(Path(tmp), args.with_sides)
