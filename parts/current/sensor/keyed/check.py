"""Test the keyed mount as a separate assembly on both MarikoNode shells."""
from pathlib import Path
from functools import partial
from itertools import combinations
import sys
HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
ARCHIVE=PARENT.parents[1]/'archive'/'sensor'/HERE.name
UPGRADES=HERE/'upgrades'
sys.path.insert(0,str(PARENT/'integral'))
import verify as v
from verify import b,c,p105,tm,np,move,rot
import pod
import r16_case
QUICK=PARENT/'quick-release'

# Service-height sides move everything above the two guides as a unit.
RISE = 10
panel_transform = partial(p105.transform, lift=RISE)
panel_fit = partial(p105.fit, lift=RISE)
panel_cable = partial(p105.cable, lift=RISE)

def read(name, *, legacy=False):
    folder=ARCHIVE/'pre-dovetail' if legacy and name in ('B14','B16') else HERE/'stl'
    m=tm.load_mesh(folder/(name+'.stl'))
    assert m.is_volume and m.body_count==1 and abs(m.bounds[0,2])<.001,name
    return m

def parts(board,angle=25,heading=0, *, legacy=False):
    assert heading in (-90,0,90)
    p=v.build(board,angle)
    p['Case']=read(board,legacy=legacy)
    p['Lid']=move(rot(tm.load_mesh(QUICK/'stl/lid.stl'),180,0),0,0,73)
    p['Carrier']=move(c.deck({'carrier':read('deck')}),0,0,RISE)
    frame=move(rot(read('upper-frame'),180,0),0,0,14)
    rail=rot(move(rot(read('panel-rail'),-45),0,0,-91.5),90,0)
    keeper=rot(move(read('keeper'),-87,-3.5,-5),-90,0)
    p['Frame']=panel_fit(frame,angle,heading)
    p['Seal']=move(tm.load_mesh(b.STL/'shared/gasket-closed.stl'),0,0,66.6)
    clip=rot(move(tm.load_mesh(QUICK/'clip-test/ribbed.stl'),0,-67.675,-6),-90,0)
    key=rot(move(read('key'),0,-88,-2),-90,0)
    for i,s in enumerate([1,-1]):
        # Only the risers rotate. Keepers always enter from the X ends,
        # with both on the high side and their jaws pointing inwards.
        p[f'Riser{i}']=move(rot(p[f'Riser{i}'],heading),0,0,RISE)
        end=rot(keeper,180 if s*heading<0 else 0)
        y=-np.sign(heading) if heading else s
        p[f'Keeper{i}']=panel_fit(move(end,0,70.5*y,0),angle,heading)
        p[f'Rail{i}']=panel_fit(move(rot(rail,180*i),18,0,23.8),angle,heading)
        p[f'Shoe{i}']=c.shoe({'shoe':read('side')},s)
        for j,x in enumerate([-22,22]):
            p[f'Key{i}{j}']=move(key,x,84.75*s,RISE)
        for j,y in enumerate([-62,0,62]):
            p[f'Clip{i}{j}']=rot(move(clip,61,y,0),180*i)
        p[f'Clip{i}3']=rot(move(rot(clip,90),2,85.5,0),180*i)
    return p

def fittings(board, *, whips=True):
    for radio in (['LoRa'] if board=='B14' else ['LoRa','WiFi']):
        fitting,whip=b.antenna(radio,2.4)
        yield c.radio_port(fitting,radio)
        if whips:
            yield c.radio_port(whip,radio)
    for _,m,_ in pod.ports():yield m
    if board=='B16':
        for key,m,_ in pod.connector((0,0,0),'MainPort'):
            if not key.startswith('Jumper'):yield move(rot(m,-90,0),*pod.MAIN)

def check_warning(p,board):
    # Read from the service end. Allow 0.1 mm around all four edges.
    case=p['Case']
    x,y,z=case.vertices.T
    region=(abs(x+10)<16.27)&(abs(z-43.4)<6.72)&(y < -76)
    draft=np.tan(np.radians(.75))
    depth=(y+78-(69.8-z)*draft)[region]
    if board=='B14':
        assert not len(depth), 'B14 must stay plain'
        return
    assert np.isclose(depth.max(),.6,atol=.002)
    face=-78+(69.8-43.4)*draft
    # Avoid testing coincident faces at the nominal 0.60 and 3 mm depths.
    backing=move(rot(b.box([32.54,13.44,2.39],[0,0,-1.8]),90.75,0),-10,face,43.4)
    b.filled(case,backing,'warning wall')
    sight=b.box([32.54,135,13.44],[-10,-145.38,43.4])
    for name,m in p.items():
        b.clear(sight,m,'warning visibility '+name)
    for name,m,_ in pod.connector((0,0,0),'MainPort'):
        b.clear(sight,move(rot(m,-90,0),*pod.MAIN),'warning visibility '+name)


def check_tree(case):
    """Gauge the blind seat in the local frame of the drafted front wall."""
    tree = v.load('front-inlay')
    np.testing.assert_allclose(tree.extents[2],1.2,atol=.001)
    for lift in (.005, .21, .41, .61, .81, 1.01):
        b.clear(case,v.seated(tree,lift,flush=True),'front tree insertion')
    contact = tm.boolean.intersection([case,v.seated(tree,-.05,flush=True)])
    assert contact.body_count == 6, 'tree stops'
    assert .72 < contact.volume < .79, contact.volume
    # A full rectangular gauge covers the tree including both leaf tips.
    # Avoid coincident faces at the floor and the inner face of the backing.
    gauge = v.seated(b.box([42.4,46.8,2.24],[0,0,-2.725]),lift=.8)
    b.filled(case,gauge,'continuous backing behind tree')
    for name,mesh,_ in (*v.r16.radar_leads(),*v.r16.solar()):
        b.clear(case,mesh,'tree backing vs '+name)


def verify(board):
    p=parts(board,legacy=True)
    case=p['Case']
    deck=p['Carrier']
    check_warning(p,board)
    check_tree(case)
    v.check_corners(case)
    c.check_head_lips(case)
    r16_case.check_service(case, link=board=="B16")
    c.check_antenna_seat(case,20)
    if board == "B16":
        c.check_antenna_seat(case,c.WIFI_X)
    # No blind vertical cuts in the roofs of the bridge bolt tracks.
    for y in (-43,43):
        b.filled(case,b.box([1,3,16],[-60,y,61.6]),'solid track roof and rim')
    # The other six flutes still open below the skirt.
    for x,y in [(60.5,-43),(60.5,43),*b.corners(24,85)]:
        drain=b.cylinder(1.8,52,69.79,x,y)
        b.clear(case,drain,'open skirt outlet')
        b.clear(p['Lid'],drain,'skirt clearance')
    for (a,m),(k,n) in combinations(p.items(),2):
        b.clear(m,n,a+' against '+k)
    for name,mesh in p.items():
        if name.startswith('Clip'):
            b.blocked(move(mesh,0,0,.15),case,'rim catch')
            b.blocked(move(mesh,0,0,-.15),p['Lid'],'lid catch')
    for i,s in enumerate([1,-1]):
        shoe=p[f'Shoe{i}']
        # No carrier or leg latch is needed to resist outward tipping.
        # Check independently from both bearing levels.
        for z in [34,42.5,51]:
            for deg in (-3,-1,1,3):
                turn=tm.transformations.rotation_matrix(np.radians(deg),[1,0,0],[0,s*85,z])
                b.blocked(shoe.copy().apply_transform(turn),case,'tipping')
        for d in [(0,s*.6,0),(0,0,.5),(0,0,-.5),(s,0,0),(-s,0,0)]:
            b.blocked(move(shoe,*d),case,'captured slide')
        # Isolate each trailing latch, then hold both out for sideways insertion.
        cuts=[b.box([8.8,5,13],[x*s,86.5*s,53]) for x in [-47.65,28.35]]
        for cut in cuts:
            b.blocked(move(v.without(shoe,cut),s,0,0),case,'other leg alone')
        # Model each release as a cantilever with an end load. This checks
        # the tip path only, not the force or the material strain.
        if i==0:
            # The slide and post share one flat face through the joint.
            # Probe both sides of the plane, even when the STL has no seam.
            for x in (-40.75,35.25):
                edge=x+7.82
                for sign,test in [(-1,b.filled),(1,b.clear)]:
                    test(shoe,b.box([.04,14,16.6],[edge+.022*sign,88,42.5]),'flat slide face')
                # Keep square shoulders behind both lips and a broad
                # back face. The two R0.5 ends must clear the old points.
                b.filled(shoe,b.box([7.8,.3,21.5],[x+3.91,80.83,42.5]),'back bearing')
                for s in (-1,1):
                    b.filled(shoe,b.box([7.8,.3,.64],[x+3.91,84.66,42.5+s*8.71]),'return')
                    b.clear(shoe,b.box([8,1,.45],[x+3.91,81.2,42.5+s*12.95]),'rounded edge')
            lora_whip = list(fittings(board))[1]
            for x in [-47.65,28.35]:
                tip=tm.boolean.intersection([shoe,b.box([8.6,13,16],[x,92.5,51.5])])
                assert tip.volume>100
                for pull in np.linspace(.05,3.1,16):
                    t=tm.transformations.rotation_matrix(1.5*pull/22,[1,0,0],[x,97.3,54])
                    t[1,3]+=pull
                    out=tip.copy().apply_transform(t)
                    b.clear(out,case,'release lug sweep')
                    if x>0:
                        b.clear(out,lora_whip,'release lug vs fitted LoRa whip')
                assert out.bounds[0,1]>88.65
                for dx in [1,4,8.25]:
                    b.clear(move(out,dx,0,0),case,'withdrawn lug')
        core=tm.boolean.difference([shoe,*cuts])
        # As in tree-solar/motion.py, the external elbows unscrew before
        # sideways travel. Keep the panel fittings in the case throughout.
        shell=[case,p['Lid'],*fittings(board,whips=False),*[m for k,m in p.items() if k.startswith('Clip')]]
        for dx,dy in [(8.25,y) for y in range(11,0,-1)]+[(x,0) for x in np.linspace(8.25,0,12)]:
            for other in shell:b.clear(move(core,s*dx,s*dy,0),other,f'entry {i}, {dx} {dy}')
        for dx in [0,.5,2,5,10,20,35,50,75,90,115,130]:
            b.clear(move(deck,dx,0,0),shoe,'deck slide')
        # Closed slopes block spreading before the four keys go in.
        for dy in [-.5,.5]:b.blocked(move(shoe,0,dy,0),deck,'opposing mitres')
        for j in (0,1):
            key=p[f'Key{i}{j}']
            for dx in [-.45,.45]:
                b.blocked(move(key,dx,0,0),shoe,'key in shoe')
                b.blocked(move(key,dx,0,0),deck,'key in deck')
            b.blocked(move(key,0,0,1.7),shoe,'key detent')
            # Check the insertion path with the two sprung tips pinched together.
            # Approximate lateral movement of the two prongs into the slot.
            pinched=key.copy()
            u,_,z=pinched.vertices.T
            bend=np.clip((90+RISE-z)/10.8,0,1)
            u[:]-=np.sign(u-(44*j-22))*.65*bend*bend*(1.5-.5*bend)
            for h in [0,1,3,5,9,13,17,20]:
                for m in [shoe,deck]:b.clear(move(pinched,0,0,h),m,'pinched key')
            # Either key alone blocks reverse travel through the two parts.
            for dx in [-1,1]:
                b.blocked(move(key,dx,0,0),deck,'anti-slide')
        # Even with both spring tabs retracted, the two pieces held to
        # the carrier cannot withdraw together in either direction.
        b.blocked(move(core,-s,0,0),case,'opposing end stop')
    print(board,'passed joint, clip, pivot, latch and travel checks',flush=True)
    for angle in [15,25,45]:
        model=parts(board,angle,legacy=True)
        cable=panel_cable(angle,0,c.SOLAR)
        for k,m in model.items():
            if k.startswith(('Shoe','Carrier','Key')):
                b.clear(m,cable,'solar cable '+k)
                for t,n in model.items():
                    if t.startswith(('Riser','Rail','Frame','Keeper')):b.clear(m,n,k+' vs '+t)
    print(board,'passed riser and lead checks at all three angles',flush=True)

if __name__=='__main__':
    for board in ['B16','B14']:verify(board)
