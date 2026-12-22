"""Flat-print retrofit for the raised clipped solar mount. Dimensions in mm."""
import argparse
import os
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


def pinch(clip, travel):
    # Imposed cantilever motion for interference checks, not a force model.
    result = clip.copy()
    x,y,_ = result.vertices.T
    tongue = (abs(x)<18.4) & (y<105)
    t = np.clip((105-y)/16,0,1)
    x[tongue] -= np.sign(x[tongue])*travel*(t*t*(1.5-.5*t))[tongue]
    assert result.is_volume
    return result


def fitted():
    # Preload the two return ramps against the inside corners of the posts.
    return pinch(relaxed(), .48)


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
            assert b.overlap(free,post) > .2
            b.clear(clip,post,'seated hook')
            # Moving in either direction must immediately load the joint.
            for axis in np.eye(3)[:2]:
                assert b.overlap(move(clip,*(axis*.1*side)),shoe) > .01
            assert b.overlap(move(clip,0,0,side*.3),shoe) > .01
        pinched = pinch(free,1.4)
    else:
        pinched = pinch(clip,1.2)
    for travel in range(17):
        b.clear(move(pinched,0,travel,0), shoe, 'pinched insertion')
    for down in ((-.2,0,.2) if snug else (0,.6)):
        b.clear(move(clip,0,0,-down),shoe,'seated brace')


def check():
    clip = fitted()
    assert abs(clip.extents[2]-4.6)<.001
    jaw = clip.vertices[clip.vertices[:,1] > 105, 2]
    assert np.isclose(np.ptp(jaw), 4)  # Both cradles stay at 20 layers.
    mount_check(clip,parts('B16')['Shoe0'],snug=True)
    # A hard 14 mm cylinder must seat, but cannot pass the relaxed mouth.
    for x in (20, c.WIFI_X):
        gauge = b.cylinder(14,80,87,x,c.WHIP_Y)
        b.clear(gauge,clip,'14 mm grip')
        b.blocked(move(gauge,0,4,0),clip,'jaw capture')
    # Sweep a nominal whip in from the open side, with its hinge at Z49.5.
    # Impose jaw spread for a clearance check only. This is not a force model.
    spread=clip.copy()
    x,y,_=spread.vertices.T
    t=np.clip((y-(c.WHIP_Y-9))/13,0,1)
    for cx in (20,c.WIFI_X):
        x[:] += (abs(x-cx)<11)*np.sign(x-cx)*1.3*t*t*(3-2*t)
    assert spread.is_volume
    for cx in (20,c.WIFI_X):
        for angle in range(31):
            gauge=move(rot(b.cylinder(14,0,80),-angle,0),cx,c.WHIP_Y,c.PORT)
            b.clear(spread,gauge,'whip swing')
    low = move(clip,0,0,-.2)
    for board in ('B14','B16'):
        p = parts(board)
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
            for name,m in parts('B16',angle,heading).items():
                if name.startswith(('Riser','Rail','Frame','Carrier','Keeper')):
                    b.clear(m,path,'solar hardware vs brace')
            for m in panels:
                b.clear(panel_fit(m,angle,heading),path,'panel vs brace')
    print('Both panels, three tilts and three directions passed',flush=True)


def check_slice(gcode, clip_y):
    # Turn the slicer's X coordinates back into installed coordinates.
    centre=read(STEM).bounds.mean(axis=0)
    paths={}
    for z,kind,x,y,u,v in h2s.extrusions(gcode,.2,4.6):
        if kind!='Outer wall':
            continue
        for station in (87.9,94,c.WHIP_Y,c.WHIP_Y+4.1):
            cut=clip_y+station-centre[1]
            if min(y,v)<=cut<max(y,v):
                along=x+(cut-y)*(u-x)/(v-y)
                paths.setdefault((station,z),[]).append(170-along-centre[0])
    for i in range(1,24):
        z=round(.2*i,2)
        # Noses run 16 layers, mount 23, jaws 20.
        if i<=16:
            a,_,_,d=sorted(paths[87.9,z])
            assert a < -17.7 and d > 17.7
        a,l,r,d=sorted(paths[94,z])
        assert min(l-a,d-r)>2.3
        if i>20:
            continue
        for station in (c.WHIP_Y,c.WHIP_Y+4.1):
            cuts=sorted(paths[station,z])
            assert len(cuts)==8
            for offset in (0,4):
                gap=cuts[offset+2]-cuts[offset+1]
                assert (14.5<gap<15.3 if station==c.WHIP_Y else 12.3<gap<13.1)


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
        hp.PLATES[name].extend((str(HERE/'stl/side'),x,132,0) for x in (111,229))
    hp.build(work,name,profiles,False,profile_override='keyed-standard')
    check_slice(work/name/'plate_1.gcode',clip_y)
    project=name+'.3mf'
    shutil.copyfile(work/name/project,HERE/'upgrades'/project)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--with-sides', action='store_true',
                        help='Include both tall lid-clearance uprights on the clip plate')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        build(Path(tmp), args.with_sides)
