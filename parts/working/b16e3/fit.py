"""E3 mechanical screen in KiCad XY and mm above the populated PCB."""
import csv, hashlib, json, sys, tempfile
from pathlib import Path
import numpy as np
import trimesh as tm
from build import ROOT, render

E3 = ROOT.parents[2]/'r2-pcbs/MEG Radar Sensor/ESP32/b16e3/build'
SENSOR = ROOT/'sensor'
CENTRES = [22.25,42.25,64.75]
SUPPORT = 2.3
Y = 85.7
Z = 14.75


def box(low, high):
    lo,hi = map(np.array,(low,high))
    return tm.creation.box(hi-lo).apply_translation((lo+hi)/2)


def collision(m,n):
    if np.any(m.bounds[0]>=n.bounds[1]) or np.any(n.bounds[0]>=m.bounds[1]):
        return 0
    return tm.boolean.intersection([m,n]).volume


def clear(m,n,tag):
    volume = collision(m,n)
    assert abs(volume)<.001,(tag,volume)


def front():
    data = json.loads((SENSOR/'scripts/preview/b16e2.json').read_text())['items']
    report = json.loads((E3/'probe-concept.json').read_text())
    assert hashlib.sha256((E3/'MarikoNode.kicad_pcb').read_bytes()).hexdigest()==report['board_sha256']
    assert report['three_cell_proposal']['cell_centres_x_mm']==CENTRES
    result = {}
    with (E3/'review-pos.csv').open() as f:
        for row in csv.DictReader(f):
            key=row['Ref']
            x,y,a,back,u,v,w,h,z=data[key]
            assert abs(float(row['PosX'])-x)<.001 and abs(float(row['PosY'])+y)<.001
            assert float(row['Rot'])%360==a%360 and (row['Side']=='bottom')==bool(back)
            if back:continue
            if key=='U42':w,h,z=8.1,6.7,1.1
            z=z or {'F1':.9,'U60':1}[key]
            result[key]=box([u-w/2,v-h/2,0],[u+w/2,v+h/2,z])
    return result


def fit(folder):
    # A mirrored drawing coordinate system, Y increasing towards J10.
    tray,cover=[tm.load_mesh(folder/(name+'.stl')).apply_transform([
        [0,-1,0,75.5],[-1,0,0,115.7],[0,0,1,SUPPORT],[0,0,0,1]])
        for name in ('tray','cover')]
    for m in (tray,cover):
        assert m.is_volume and m.body_count==1
        print('bounds',m.bounds.round(3).tolist())
    clear(tray,cover,'tray and frame')
    cells=[tm.creation.cylinder(radius=9.25,height=69,sections=160)
           .apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
           .apply_translation([x,Y,Z]) for x in CENTRES]
    # Check the upper frame outside the two intentionally preloaded ends.
    middle=tm.boolean.intersection([cover,box([10,51.7,0],[77,119.7,26])])
    for cell in cells:
        clear(tray,cell,'tray seat')
        clear(middle,cell,'roof')
    probe=box([52.1,83.95,0],[54.9,87.45,18.75])
    # Full insertion prism for 2.8 x 3.5 body plus 0.5 mm each side.
    tool=box([51.6,83.45,-1],[55.4,87.95,30])
    # Worst-case rectangular plug corridor, larger than the shroud outline.
    plug=box([4.05,78.2,0],[12.75,85.25,10.4])
    insertion=box([4.05,78.2,0],[12.75,85.25,30])
    leads=box([5.9,80.5,9.8],[10.9,84,26])
    for m in [tray,cover,*cells]:
        for name,env in [('probe',probe),('lowering',tool),('J2 plug',plug),('wires',leads)]:
            clear(m,env,name)
    assert collision(cover,insertion)>0  # upper rail overhangs J2
    for m in [tray,*cells]:
        clear(m,insertion,'J2 insertion before cover')
    print('J2 insertion with cover blocked. Connect before fitting upper frame.')
    # Clearance is tighter during insertion than when the plug is seated.
    for height in (10.4,Z):
        xmin=CENTRES[0]-np.sqrt(9.25**2-(Z-height)**2)
        print('J2 cell clearance at Z',height,round(xmin-12.75,3))
    for diameter in [18.0,18.5,18.6]:
        gap=(22.5-diameter-2.8)/2
        print('diameter / nominal / 0.25 offset, tight side',diameter,round(gap,3),round(gap-.25,3))
    # A vertical boot using the entire USB cutout is a negative control.
    boot=box([0,97.675,0],[12.65,112.7,12])
    assert collision(boot,tray)>0
    print('J15 full-cutout boot blocked. Confirm actual boot envelope.')
    pads=[box([x,yy,0],[x+6,yy+8,SUPPORT])
          for x in [18,39,62] for yy in [60,103]]
    limits=front()
    print('component envelopes',len(limits))
    for name,part in limits.items():
        for m in [tray,cover,*cells,*pads,probe]:
            clear(m,part,name)
    for pad in pads:
        clear(pad,tool,'pad')
    # Include SOIC lead and toe corridor as far inboard as the actual pads.
    clear(tray,box([74.3,80.5,0],[81.2,85.5,1.75]),'U12 lands')
    case=tm.load_mesh(SENSOR/'keyed/stl/B16.stl')
    lid=tm.load_mesh(SENSOR/'quick-release/stl/lid.stl')
    for m in [tray,cover,*cells,*pads,probe,plug,leads]:
        world=m.copy().apply_transform([[1,0,0,-43.5],[0,-1,0,68.5],[0,0,1,42.3],[0,0,0,1]])
        clear(world,case,'shell')
        clear(world.copy().apply_transform(np.diag([1,-1,-1,1])).apply_translation([0,0,73]),lid,'lid')
    print('Screen passed. J2 plug and lead dimensions are trial envelopes.')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        render(Path(tmp))
        fit(Path(tmp))
