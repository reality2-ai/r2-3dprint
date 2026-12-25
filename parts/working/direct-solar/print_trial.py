"""Generate and re-slice the separate H2S test project. No printer connection."""
from pathlib import Path
from itertools import combinations
import json
import shutil
import subprocess
import tempfile

from study import (HERE, KEYED, b, tm, np, rot, joint, crop, model, parts, place,
                   panel_transform, base_items)
import h2s
import h2s_plates as hp

NAME = 'Five-piece-solar-H2S'
PROFILE = 'keyed-standard'


def sample(frame,holder):
    # Section of the tall sideways 25° holder. Trim back the plain ends and
    # tie the three fingers together with a short flat foot outside the lugs.
    z = panel_transform(25,90)[2,3]
    fingers = crop(holder,[78,37,31],[0,-68.5,z+20])
    heel = b.box([74,6,10],[0,-84,z+25])
    fork = tm.boolean.union([fingers,heel])
    lug = crop(frame,[62,20,24],[0,-70.5,-5.1])
    # Preserve the existing pin dimensions and both snap shoulders.
    for part in (lug, joint.pin().apply_translation([0,-joint.PITCH,joint.Z_PIN])):
        b.clear(fork,place(part,25,90),'coupon fit')
    return rot(fork,90,0),rot(lug,180,0)


def layouts():
    p = parts('B16')
    frame = dict(base_items(p))['Frame']
    pairs = {(a,d):pair for a,d,pair in model(p) if d>=0}
    fork,lug = sample(frame,pairs[25,90][1])
    pin = joint.pin()
    yield 'Test - pin and joint', [('fork',fork,170,110),('lugs',lug,170,165),('pin',pin,170,210)]
    yield 'Base and two pins', [('base',rot(frame,180,0),170,153),
                               ('pin',pin,115,270),('pin',pin,225,270)]
    for (a,d), pair in pairs.items():
        tag = 'Side' if d else 'Outward'
        labels = ['short','tall'] if d else ['antenna','USB']
        yield f'{tag} {a} deg', [(f'{tag}-{a}-{label}',rot(h,-90*s,0),170-65*s,160)
                                for label,h,s in zip(labels,pair,[1,-1])]
    for title,stems,turn in [('P105',['panel-rail']*2,-45),
                             ('FIT0600',['fit0600-rf','fit0600-usb'],0)]:
        yield title+' rails', [(stem,rot(tm.load_mesh(KEYED/'stl'/f'{stem}.stl'),turn),170,y)
                               for stem,y in zip(stems,[120,200])]


def verify_pin(gcode, x0, y0):
    # Cross the slot in the actual toolpaths. Account for 0.42 mm outer walls.
    paths = {}
    for z,kind,x,y,u,w in h2s.extrusions(gcode,.2,7.2):
        if kind not in ('Outer wall','Overhang wall') or abs(y-y0)>8:
            continue
        for dx in (24,38):
            test = x0-.5+dx
            if min(x,u)<=test<max(x,u):
                paths.setdefault((dx,z),[]).append(y+(w-y)*(test-x)/(u-x)-y0)
    for i in range(1,37):
        walls = sorted(paths[24,round(i*.2,2)])
        assert len(walls)==4 and walls[2]-walls[1]>3, 'closed pin slot'
    tips = sorted(paths[38,3.6])
    assert tips[0]<-4.7 and tips[-1]>4.7, 'missing pin tips'


def build(folder):
    plates = {}
    for i,(title,models) in enumerate(layouts(),1):
        group = []
        for j,(label,mesh,x,y) in enumerate(models,1):
            m = mesh.copy()
            assert m.is_volume and m.body_count==1, label
            m.apply_translation([x,y,m.extents[2]/2]-m.bounds.mean(axis=0))
            assert np.all(m.bounds[0,:2]>=10) and np.all(m.bounds[1,:2]<=[330,310]),label
            group.append((Path(f'{i:02}-{j:02}-{label}.stl'),m))
        for (_,m),(_,n) in combinations(group,2):
            assert np.maximum(m.bounds[0]-n.bounds[1],n.bounds[0]-m.bounds[1])[:2].max()>=16
        plates[title] = group
    loc = subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles = Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    models = sum(plates.values(),[])
    project = folder/(NAME+'.3mf')
    h2s.export_project(folder,profiles,NAME,PROFILE,models)
    hp.prepare(project,plates,columns=4,settings_for=lambda _: {})
    for i,group in enumerate(plates.values()):
        for _,mesh in group:
            mesh.apply_translation(hp.origin(i,columns=4))
    h2s.verify_models(project,profiles,PROFILE,models)
    h2s.slice_project(folder,NAME)
    result = json.loads((folder/'result.json').read_text())
    assert result['return_code']==0,result.get('error_string')
    for i,((title,group),plate) in enumerate(zip(plates.items(),result['sliced_plates'],strict=True),1):
        assert plate['id']==i and plate['filament_change_times']==0
        print(i,*h2s.plate_estimate(plate,title,[file.name for file,_ in group]),flush=True)
    verify_pin(folder/'plate_1.gcode',170,210)
    for x in (115,225):
        verify_pin(folder/'plate_2.gcode',x,270)
    shutil.copyfile(project,HERE/project.name)


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        build(Path(tmp))
