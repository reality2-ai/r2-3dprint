"""Optional service-end cable guide. Model the P105 and detachable A3 cable in mm."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile

from check import (HERE, UPGRADES, b, c, np, tm, move, rot, read, parts, fittings,
                   panel_fit, panel_transform, p105, pod)
from service_check import LIFT, TRAVEL
import pod_a3
import antenna_clip
import h2s
import h2s_plates as hp
from printer_profiles import PROFILE, REINFORCED_CLIP

NAME = 'Cable-clip-H2S'
STEM = 'cable-clip'
SOLAR = 38
SENSOR = -38


def fitted():
    return move(rot(read(STEM), 180, 0), 0, 0, 85.6)


def jumper():
    for name, mesh, _ in pod.connector((0,0,0),'MainPort'):
        if name.startswith('Jumper'):
            yield name, move(rot(mesh,-90,0),*pod.MAIN)


def rounded(points, radius):
    """Tangent arcs with near-uniform sampling before sweeping the jacket."""
    points = np.array(points,float)
    path = [points[0]]

    def straight(end):
        steps=max(1,round(np.linalg.norm(end-path[-1])/4))
        path.extend(np.linspace(path[-1],end,steps+1)[1:])

    for a,o,d in zip(points,points[1:],points[2:]):
        incoming=(o-a)/np.linalg.norm(o-a)
        outgoing=(d-o)/np.linalg.norm(d-o)
        turn=np.arccos(incoming @ outgoing)
        normal=(outgoing-incoming*np.cos(turn))/np.sin(turn)
        start=o-radius*np.tan(turn/2)*incoming
        assert (start-path[-1]) @ incoming>0, (o,start,path[-1])
        straight(start)
        for t in np.linspace(0,turn,max(3,round(radius*turn/4))+1)[1:]:
            path.append(start+radius*(np.sin(t)*incoming+(1-np.cos(t))*normal))
    straight(points[-1])
    return np.array(path)


def solar(angle, heading):
    # Same junction and lead exit as the stock P105 preview. Cross outside
    # the lid sweep, returning along the floor outside the radar lens.
    end = tm.transform_points([[120,0,-16],[120,0,20],[68,0,20]],
                              panel_transform(angle,heading))
    path=rounded([(*c.SOLAR,0),(*c.SOLAR,-48),(SOLAR,40,-48),
                  (SOLAR,-118,-48),(SOLAR,-118,108),(99,-118,108),
                  (95 if angle==45 and heading==0 else 115,-64,98),*end],15)
    return b.lead(path,diameter=3.2)


def sensor():
    # Keep the return leg to the left of the service warning. The gradual
    # lateral shift starts beyond the plug, leaving a straight exit.
    x,y,z = pod.MAIN
    u,v,w = pod_a3.REMOTE
    path=rounded([(SENSOR,y-61.85,z),(SENSOR,-192,z),(SENSOR,-192,119),
                  (SENSOR,-118,119),(SENSOR,-118,-98),(u,v,-98),(u,v,w)],29)
    distance=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    t=np.clip((distance-4)/62,0,1)
    path[:,0]+=(x-SENSOR)*(1-t*t*(3-2*t))
    return pod.line(path,5.8)


def length(mesh):
    centres = mesh.vertices.reshape(-1,16,3).mean(axis=1)
    return np.linalg.norm(np.diff(centres,axis=0),axis=1).sum()


def check_slice(gcode, clip_x=170, clip_y=160):
    # Verify both spring arms on each jaw and the two hooks after slicing.
    # Read the selected profile. The mini, A1 and H2S compensate the
    # first perimeter by different amounts on each side of a gap.
    with gcode.open() as lines:
        settings = {}
        for line in lines:
            if line.startswith('; CONFIG_BLOCK_END'):
                break
            key, sep, value = line.partition(' = ')
            if sep and key in ('; elefant_foot_compensation','; initial_layer_line_width','; outer_wall_line_width'):
                settings[key[2:]] = float(value)
    extra = (settings['initial_layer_line_width'] - settings['outer_wall_line_width']
             + 2*settings['elefant_foot_compensation'])
    centre=read(STEM).bounds.mean(axis=0)
    paths={}
    for z,kind,x,y,u,v in h2s.extrusions(gcode,.2,4):
        if kind!='Outer wall':
            continue
        for station in (87.9,94,102,116.5,120.33,121.63):
            cut=clip_y+station-centre[1]
            if min(y,v)<=cut<max(y,v):
                along=x+(cut-y)*(u-x)/(v-y)
                local=along-clip_x+centre[0]
                if abs(local)<46:  # Exclude neighbours on the combined plate.
                    paths.setdefault((station,z),[]).append(local)
    for i in range(1,21):
        z=round(.2*i,2)
        if i<=15:
            a,_,_,d=sorted(paths[87.9,z])
            assert a < -17.4 and d > 17.4
        a,l,r,d=sorted(paths[94,z])
        assert min(l-a,d-r)>1.7
        # A linked pad has a single unbroken interval on either side.
        a,l,r,d=sorted(paths[102,z])
        assert min(l-a,d-r)>10, (z,a,l,r,d)
        for cx,mouth,gap in ((SOLAR,120.33,2.5),(SENSOR,121.63,4.9)):
            for station in (116.5,mouth):
                a,l,r,d=sorted(x for x in paths[station,z] if abs(x-cx)<9)
                # Elephant foot compensation pulls in the first perimeter.
                allowance = extra if i==1 else 0
                assert min(l-a,d-r)+allowance>1.45
                if station==mouth:
                    assert gap+.30 < r-l-allowance < gap+.58


def build(work):
    path=HERE/'stl'/STEM
    subprocess.run([os.getenv('OPENSCAD','openscad'),'--hardwarnings','--export-format',
                    'binstl','-o',path.with_suffix('.stl'),HERE/'cable_clip.scad'],check=True)
    check()
    loc=subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles=Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    hp.PLATES[NAME]=[(str(path),170,160,0)]
    models=hp.layout(NAME)
    project=work/(NAME+'.3mf')
    presets=h2s.settings(profiles,PROFILE)
    presets[2].update(REINFORCED_CLIP, name='Mariko reinforced clip 0.20 @BBL H2S')
    h2s.export_project(work,profiles,NAME,PROFILE,models,presets=presets)
    h2s.verify_models(project,profiles,PROFILE,models,presets=presets)
    h2s.slice_project(work,NAME)
    result=json.loads((work/'result.json').read_text())
    assert result['return_code']==0, result['error_string']
    plate,=result['sliced_plates']
    print(h2s.plate_estimate(plate,NAME,[file.name for file,_ in models]))
    gcode=work/'plate_1.gcode'
    check_slice(gcode)
    assert not any(k=='Sparse infill' for _,k,*_ in h2s.extrusions(gcode,.2,4))
    shutil.copyfile(project,UPGRADES/project.name)


def check():
    guide=fitted()
    for sign in (-1,1):
        b.filled(guide,b.box([2.4,5.5,3.8],[17.7*sign,-102.7,83.6]),'hook to pad link')
    assert np.isclose(guide.extents[2],4)
    sides=parts('B16')
    # Same side, turned round. Neither accessory requires new holes.
    turned=rot(sides['Shoe1'],180)
    assert abs(b.overlap(turned,sides['Shoe0'])-turned.volume)<.01
    antenna_clip.mount_check(rot(guide,180),turned)
    for x,d in ((SOLAR,3.2),(SENSOR,5.8)):
        gauge=b.cylinder(d,79,87,x,-118)
        b.clear(gauge,guide,'seated jacket')
        b.blocked(move(gauge,0,-d/2-.73,0),guide,'jaw capture')
        # Impose a small spread of both tips for side loading. This only
        # checks the swept space and makes no prediction of snap force.
        spread=guide.copy()
        sx,sy,_=spread.vertices.T
        jaw=np.abs(sx-x)<8
        t=np.clip((-sy-110)/(8+d/2+.73),0,1)
        flex=.55 if x==SOLAR else .65
        sx[jaw]+=np.sign(sx[jaw]-x)*flex*t[jaw]**2*(1.5-.5*t[jaw])
        assert spread.is_volume
        for travel in np.linspace(0,10,21):
            b.clear(spread,move(gauge,0,-travel,0),'lay in cable')
    cat=sensor()
    b.clear(cat,b.box([32.54,135,13.44],[-10,-145.38,43.4]),'warning visibility')
    b.clear(cat,b.box([12,300,12],[-82,-76,7]),'pin withdrawal')
    print('Sensor exposed length',round(length(cat)))
    low=move(guide,0,0,-.6)
    for board in ('B14','B16'):
        p=parts(board)
        hardware={**p,**dict(enumerate(fittings(board)))}
        if board=='B16':
            hardware.update(jumper())
        lo,hi=move(p['Lid'],0,0,LIFT).bounds.copy()
        hi[0]+=TRAVEL
        hardware['lid sweep']=b.box(hi-lo+1,(lo+hi)/2)
        latch=p['Clip13']
        hardware['latch release']=tm.util.concatenate([latch,move(latch,0,-15,0)]).convex_hull
        for obj in [guide,low,solar(25,0)]+([cat] if board=='B16' else []):
            for n,mesh in hardware.items():
                b.clear(obj,mesh,board+' '+str(n))
        print(board,'service checks passed')
    # Shared hardware. Vary only the parts that move with panel direction.
    for angle in (15,25,45):
        for heading in (-90,0,90):
            pv=solar(angle,heading)
            p=parts('B16',angle,heading)
            check_parts={n:m for n,m in p.items()
                         if n.startswith(('Riser','Rail','Frame','Carrier','Keeper'))}
            check_parts['panel']=panel_fit(p105.rim(),angle,heading)
            check_parts['junction']=panel_fit(p105.junction(),angle,heading)
            check_parts['lid sweep']=hardware['lid sweep']
            for n,m in check_parts.items():
                for obj in (pv,cat,guide):
                    b.clear(obj,m,n)
            for obj in (pv,cat):
                for clip in (guide,low):
                    b.clear(obj,clip,'jacket through guide')
            b.clear(pv,cat,'crossing cables')
            print(angle,heading,'P105 exterior length',round(length(pv)))


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        build(Path(tmp))
