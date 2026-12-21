"""Check and export the separate 25 degree quick-release prototype, units mm."""
from pathlib import Path
from itertools import combinations
import sys, json
import numpy as np
import trimesh as tm

HOME = Path(__file__).resolve().parent
ARCHIVE = HOME.parents[2]/'archive'/'sensor'/HOME.name
SCRIPTS = HOME.parent/'scripts'
sys.path[:0] = [str(SCRIPTS),str(SCRIPTS/'preview')]
import build as b
import compact as c
import p105
import r16


def load(name):
    m = tm.load_mesh(HOME/'stl'/f'{name}.stl')
    assert m.body_count == 1 and m.is_volume and abs(m.bounds[0,2]) < .001, name
    return m


def rot(m,deg,axis=2):
    return m.copy().apply_transform(tm.transformations.rotation_matrix(np.radians(deg),np.eye(3)[axis]))


def move(m,*xyz):
    return m.copy().apply_translation(xyz)


def upright(name):
    m=load(name)
    if name=='clasp':
        return rot(move(m,0,-67.675,-6),-90,0)
    return rot(move(m,0,0,-m.extents[2]/2),-90,0)


def board(name):
    if name=='B14':
        data=json.loads((SCRIPTS/'preview/b14.json').read_text())
        contour=r16.CS([[r16.xy(*p) for p in reversed(data['edge'])]])
    else:
        data=r16.DATA
        contour=r16.outline()
    np.testing.assert_allclose(sorted(r16.POSTS),sorted(r16.xy(*data['items'][f'H{i}'][:2]) for i in range(1,5)))
    return r16.slab(contour-r16.pads(3.2),r16.SEAT,r16.TOP)


def build(name, clasp=None):
    sun=lambda m:p105.fit(m,25)
    plate=load('frame').apply_transform(np.diag([1,-1,-1,1])).apply_translation([0,0,14])
    rail=rot(move(rot(load('rail'),-45),0,0,-91.5),90,0).apply_translation([18,0,23.8])
    parts={k:load(k) for k in ('shoe','beam','carrier')}
    lid=move(rot(load('lid'),180,0),0,0,73)
    case=load(name)
    pcb=board(name)
    pin= upright('pin')
    side=rot(pin,-90,0)
    if clasp is None: clasp=upright('clasp')
    screw=tm.boolean.union([c.m3_head(42.3), b.cylinder(3,40.7,42.35), b.cylinder(2.6,32.3,40.75)])
    fixed={'Case':case,'Lid':lid,'PCB':pcb,'Carrier':c.deck(parts),'Frame':sun(plate)}
    fast={}
    for i,(x,y) in enumerate(r16.POSTS):
        fixed[f'BoardScrew{i}']=move(screw,x,y,0)
    for half in range(2):
        flip=lambda m:rot(m,half*180)
        s=1-2*half
        for j,y in enumerate([-62,0,62]):
            fast[f'Clasp{half}{j}']=flip(move(clasp,61,y,0))
        fast[f'Clasp{half}3']=flip(move(rot(clasp,90),2,85.5,0))
        fixed[f'Shoe{half}']=c.shoe(parts,s)
        fixed[f'Riser{half}']=c.shift(b.beam_mesh(parts,70.5*s,25),c.RISE)
        fixed[f'Rail{half}']=sun(move(flip(move(rail,-18,0,0)),18,0,0))
        fast[f'ShoePin{half}']=flip(move(side,38,99,57.5))
        fast[f'DeckPin{half}']=flip(move(side,0,99,86))
        fast[f'FootPin{half}']=move(rot(pin,90),46.5,s*70.5,100)
        fast[f'FramePin{half}']=sun(move(pin,-18,s*70.5,14))
        fast[f'RailPin{half}']=sun(move(flip(move(side,24,91.5,10)),18,0,0))
    assert len(fast)==18
    return fixed,fast


def verify(fixed,fast,name):
    # Check assembled solids. Real plugs, board components and wiring need a bench trial.
    for (a,m),(d,n) in combinations({**fixed,**fast}.items(),2):
        b.clear(m,n,a+' vs '+d)
    seal=move(tm.load_mesh(b.STL/'shared/gasket-closed.stl'),0,0,66.6)
    for label,m in {**fast,'Case':fixed['Case'],'Lid':fixed['Lid']}.items():
        b.clear(m,seal,label+' vs seal')
    for label,m in fast.items():
        if label.startswith('Clasp'):
            b.blocked(move(m,0,0,.15),fixed['Case'],label+' base catch')
            b.blocked(move(m,0,0,-.15),fixed['Lid'],label+' cap catch')
            out=np.array([0,1,0]) if label.endswith('3') else np.array([1,0,0])
            if label[-2]=='1': out=-out
            b.blocked(move(m,*out),fixed['Case'],label+' retaining nib')
        if 'Pin' in label:
            i=label[-1]
            direction = [0,1-2*int(i),0]
            if label.startswith('Foot'): direction=[0,0,1]
            if label.startswith('Frame'): direction=p105.transform(25,0)[:3,2]
            receiver={'Shoe':'Case','Deck':'Carrier','Foot':'Carrier',
                      'Frame':'Riser'+i,'Rail':'Frame'}[label.split('Pin')[0]]
            assert b.overlap(move(m,*direction),fixed[receiver])>.02,label
            for distance in [1,6,12,18]:
                step=move(m,*(np.array(direction)*distance))
                # Only the mating parts are allowed in the extraction envelope.
                targets={'Shoe':['Case','Shoe'+i],'Deck':['Shoe'+i,'Carrier'],
                         'Foot':['Riser'+i,'Carrier'],'Frame':['Frame','Riser'+i],
                         'Rail':['Rail'+i,'Frame']}[label.split('Pin')[0]]
                for key,n in fixed.items():
                    if key in targets or (label.startswith('Frame') and key.startswith('Rail')):continue
                    b.clear(step,n,label+' approach '+key)
    for radio in (['LoRa'] if name=='B14' else ['LoRa','WiFi']):
        for part in b.antenna(radio,2.4):
            for key,m in fast.items():
                b.clear(m,c.radio_port(part,radio),key+' vs '+radio)
    for label,part,_ in p105.display_parts():
        if label in ('Board','Skin','Cells','Junction'):
            for key,m in fast.items():
                b.clear(m,p105.fit(part,25),key+' vs '+label)
    for k in ['Clasp00','Clasp01','Clasp02','Clasp03','Clasp10','Clasp11','Clasp12','Clasp13']:
        for i in (0,1):
            for dx in [-9,0,9]:
                b.clear(fast[k],move(fixed[f'Shoe{i}'],dx,0,0),'shoe travel '+k)
    print(name,'passed assembled fit, board, solar and 18 retainer checks',flush=True)


if __name__=='__main__':
    for name in ['B14','B16']:
        verify(*build(name),name)
