"""Check and export the separate 15, 25 and 45 degree integral latch prototype, units mm."""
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


def seated(tree, lift=0, *, flush=False):
    """Rotate the bed face onto the 0.75 degree drafted front."""
    z=27.4
    surface=54+(z-69.8)*np.tan(np.radians(.75))
    upright=rot(rot(tree,90,0),90)
    depth = tree.extents[2] if flush else .8
    return move(rot(move(upright,lift-depth,0,0),.75,1),surface,0,z)


def check_corners(case):
    """Probe all four former screw axes, curved walls and gasket seats."""
    for sx in (-1,1):
        for sy in (-1,1):
            # The straight cavity runs from the floor to the start of the flare.
            x,y=46.5*sx,70.5*sy
            b.clear(case,b.cylinder(4.6,2.5,53.3,x,y),'former lid column')
            b.filled(case,b.box([2,2,2],[x,y,1.2]),'closed floor')
            b.filled(case,b.box([1,1,50],[49.55*sx,73.55*sy,28]),'rounded wall')
            # Follow the inner face on the diagonal where the wall is
            # farthest from the seal. Limit the overhang to one layer per layer.
            direction=np.array([sx,sy,0])/np.sqrt(2)
            origin=np.array([25*sx,49*sy,0])
            lines=tm.intersections.mesh_plane(case,[direction[0],-direction[1],0],origin)
            z=lines[:,:,2]
            radius=(lines-origin)@direction
            inner=[]
            for h in np.arange(52.7,65.7,.2):
                hit=(z.min(axis=1)<h)&(z.max(axis=1)>=h)
                t=(h-z[hit,0])/(z[hit,1]-z[hit,0])
                distances=radius[hit,0]*(1-t)+radius[hit,1]*t
                inner.append(min(distances[distances>0]))
            assert max(-np.diff(inner))<.201, (sx,sy,'ledge below rim')
            # The 25 mm radius seal turns about (25,49) in each quadrant.
            r=25/np.sqrt(2)
            b.filled(case,b.box([1,1,.9],[(25+r)*sx,(49+r)*sy,66.05]),'groove floor')
    for x,y in r16.POSTS:
        b.filled(case,b.cylinder(6.8,2.5,r16.SEAT-10.1,x,y),'PCB standoff')
        b.clear(case,b.cylinder(2.6,r16.SEAT-9.9,r16.SEAT,x,y),'PCB pilot')


def check_inlay():
    import manifold3d as md
    tree=load('front-inlay')
    np.testing.assert_allclose(tree.extents,[41.68,45.744,1.2],atol=.003)
    # A 1 mm diameter tool must be able to follow a continuous path
    # through the necks and scrolls, away from the six contact pads.
    solid=md.Manifold(md.Mesh64(np.ascontiguousarray(tree.vertices),
                                np.ascontiguousarray(tree.faces,dtype=np.uint64)))
    face=solid.slice(1.)
    assert face.num_contour()==2 and len(face.offset(-.5).decompose())==1
    for name in ['B14','B16']:
        case=load(name)
        for lift,reach in [(.003,20.74),(.26,20.84)]:
            # Avoid coplanar contact with the floor. At partial withdrawal
            # both leaf lugs encounter the lip. Seated, only the pads grip.
            hit=tm.boolean.intersection([case,seated(tree,lift)])
            assert hit.is_volume and hit.body_count==6
            np.testing.assert_allclose(hit.bounds[:,1],[-reach,reach],atol=.005)
            points=hit.vertices[:,1:]
            centres=np.array([[0,4.55],[0,50.2],[12.8,9.4],[-12.8,9.4],
                              [20.7,28.94],[-20.7,28.94]])
            distances=np.linalg.norm(points[:,None]-centres,axis=2)
            assert distances.min(axis=1).max()<.9 and distances.min(axis=0).max()<.5
    print('Front tree passes 1 mm neck check and six contact checks on both cases')


def board(name):
    if name=='B14':
        data=json.loads((SCRIPTS/'preview/b14.json').read_text())
        contour=r16.CS([[r16.xy(*p) for p in reversed(data['edge'])]])
    else:
        data=r16.DATA
        contour=r16.outline()
    np.testing.assert_allclose(sorted(r16.POSTS),sorted(r16.xy(*data['items'][f'H{i}'][:2]) for i in range(1,5)))
    return r16.slab(contour-r16.pads(3.2),r16.SEAT,r16.TOP)


def build(name,angle=25):
    sun=lambda m:p105.fit(m,angle)
    plate=load('frame').apply_transform(np.diag([1,-1,-1,1])).apply_translation([0,0,14])
    rail=rot(move(rot(load('rail'),-45),0,0,-91.5),90,0).apply_translation([18,0,23.8])
    parts={k:load(k) for k in ('shoe',b.BEAMS[angle],'carrier')}
    lid=move(rot(load('lid'),180,0),0,0,73)
    case=load(name)
    pcb=board(name)
    screw=tm.boolean.union([c.m3_head(42.3), b.cylinder(3,40.7,42.35), b.cylinder(2.6,32.3,40.75)])
    fixed={'Case':case,'Lid':lid,'PCB':pcb,'Carrier':c.deck(parts),'Frame':sun(plate)}
    for i,(x,y) in enumerate(r16.POSTS):
        fixed[f'BoardScrew{i}']=move(screw,x,y,0)
    for half in range(2):
        flip=lambda m:rot(m,half*180)
        s=1-2*half
        fixed[f'Shoe{half}']=c.shoe(parts,s)
        fixed[f'Riser{half}']=c.shift(b.beam_mesh(parts,70.5*s,angle),c.RISE)
        fixed[f'Rail{half}']=sun(move(flip(move(rail,-18,0,0)),18,0,0))
    return fixed


def holder(name):
    cells,x,y,pad=(2,-6.7,-26.7,2) if name=='B14' else (3,0,-17.2,.8)
    width=20*cells+1.5
    result={}
    for k in ('base','frame'):
        m=tm.load_mesh(b.STL/(b.battery_stem(cells,k)+'.stl'))
        if k=='frame': m=move(rot(m,180,0),0,width,20.7)
        result['Battery'+k]=move(rot(m,90),x+width/2,y-30,r16.TOP+pad)
    for i in range(cells):
        result['Cell'+str(i)]=move(rot(b.cylinder(18.5,-34.5,34.5),90,0),20*i-10*(cells-1)+x,y,r16.TOP+pad+12.45)
    return result


def check_leg_release(pack, obstacles):
    """Prescribed outward pull at the toe, then lift. No force or material model."""
    base, frame = pack['Batterybase'], pack['Batteryframe']
    # Both frames are centred on the cell row. The side ribs project
    # 0.7 mm beyond each edge, and the centre of the jaws is X30 locally.
    x0,x1 = frame.bounds[:,0]
    yc = np.mean(base.bounds[:,1])
    deck = base.bounds[0,2]
    for edge,sign in [(x0+.7,-1),(x1-.7,1)]:
        centre = [edge,yc,deck+9.5]
        leg = tm.boolean.intersection([frame,b.box([7,12,13],centre)])
        assert leg.is_volume
        assert b.overlap(move(leg,0,0,.35),base)>.74, 'missing toe engagement'
        sweep = b.box([7,13,18],[edge,yc,deck+12])
        nearby = [(k,m) for k,m in obstacles.items() if b.overlap(m,sweep)>.001]
        u = np.maximum(0,(deck+17.2-leg.vertices[:,2])/(17.2-4.9))
        profile = np.where(u<1,u*u*(3-u)/2,1+1.5*(u-1))
        for pull in np.linspace(0,.85,18):
            opened = leg.copy()
            opened.vertices[:,0] += sign*pull*profile
            for lift in ([0] if pull<.85 else np.linspace(0,3.5,36)):
                tip = move(opened,0,0,lift)
                b.clear(tip,base,'toe release')
                for label,mesh in nearby:
                    b.clear(tip,mesh,'release vs '+label)


def check_holder(name):
    parts=build(name)
    data=json.loads((SCRIPTS/'preview/b14.json').read_text()) if name=='B14' else r16.DATA
    for k,m,_ in r16.components(data,b14=name=='B14'):
        parts[k]=m
    pack=holder(name)
    b.clear(pack['Batterybase'],pack['Batteryframe'],'closed holder')
    for label,mesh in pack.items():
        for k,m in parts.items():
            b.clear(mesh,m,label+' vs '+k)
    check_leg_release(pack,parts)
    print(name,'holder and cells clear the modelled board components, fasteners and case')


def check(name,angle=25):
    parts=build(name,angle)
    parts['Seal']=move(tm.load_mesh(b.STL/'shared/gasket-closed.stl'),0,0,66.6)
    for radio in (['LoRa'] if name=='B14' else ['LoRa','WiFi']):
        for j,part in enumerate(b.antenna(radio,2.4)):
            parts[radio+str(j)]=c.radio_port(part,radio)
    for label,m,_ in p105.display_parts():
        if label in ('Board','Skin','Cells','Junction'):
            parts[label]=p105.fit(m,angle)
    import pod
    fittings=list(pod.ports())
    if name=='B16':
        fittings.extend((key,move(rot(m,-90,0),*pod.MAIN),col)
                        for key,m,col in pod.connector((0,0,0),'MainPort') if not key.startswith('Jumper'))
    for key,m,_ in fittings:
        for label in ['Lid','Shoe0','Shoe1']:
            b.clear(m,parts[label],key+' vs '+label)
        for i in range(2):
            for x in [2,4,6,8.25]:
                b.clear(m,move(parts['Shoe'+str(i)],(1-2*i)*x,0,0),key+' vs sliding shoe')
    for (a,m),(d,n) in combinations(parts.items(),2):
        if any(k.startswith(('Rail','Riser','Shoe','Carrier','Frame','Case','Lid','BoardScrew','PCB')) for k in [a,d]):
            b.clear(m,n,a+' vs '+d)
    return parts

def without(mesh,cutter):
    return tm.boolean.difference([mesh,cutter])

def travel(parts,angle=25):
    # Simulate retracted teeth by removing ONLY their projecting volumes.
    # This checks the hard clearances independently of predicted spring force.
    lid,base,deck=map(parts.get,['Lid','Case','Carrier'])
    tilt=p105.transform(angle,0)[:3,0]
    frame=parts['Frame']
    for i,s in enumerate([1,-1]):
        shoe,riser,rail=[parts[k+str(i)] for k in ['Shoe','Riser','Rail']]
        b.blocked(move(shoe,s,0,0),base,'shoe lock')
        b.blocked(move(deck,1,0,0),shoe,'carrier lock')
        b.blocked(move(riser,1,0,0),deck,'foot lock')
        b.blocked(move(frame,*tilt),riser,'top lock')
        b.blocked(move(frame,*-tilt),riser,'top reverse lock')
        b.blocked(move(rail,*tilt),frame,'rail lock')
        b.blocked(move(deck,0,0,1.2),shoe,'shelf')
        b.blocked(move(riser,0,0,1.3),deck,'foot')
        b.blocked(move(frame,*(p105.transform(angle,0)[:3,2]*1.3)),riser,'head')
        # Both independent shoulders must stop reverse motion. Test each
        # with the other completely retracted, then clear both for entry.
        catches=[b.box([8.8,5,13],[x*s,86.5*s,53]) for x in [-47.65,28.35]]
        for cut in catches:
            b.blocked(move(without(shoe,cut),s,0,0),base,'one leg locked')
        for cut in catches:
            shoe=without(shoe,cut)
        shoe=without(shoe,b.box([8,4,5],[0,86.3*s,86]))
        riser=without(riser,b.box([6,13,3],[75.3,70.5*s,87.2]))
        riser=without(riser,p105.fit(b.box([6,13,3],[-74,70.5*s,7.8]),angle))
        rail=without(rail,p105.fit(b.box([7,3,4],[18+24*s,85.65*s,11.55]),angle))
        for y in [11,10,7,4,2,1,0]:
            entry=move(shoe,8.25*s,y*s,0)
            b.clear(entry,base,'shoe insertion')
            b.clear(entry,lid,'shoe entry under lid')
            for k,m in parts.items():
                if k.startswith(('LoRa','WiFi')):b.clear(entry,m,'shoe entry by '+k)
        for x in np.linspace(0,8.25,12):
            shifted=move(shoe,x*s,0,0)
            for k,m in parts.items():
                if k in ['Case','Lid'] or k.startswith(('LoRa','WiFi','Port')):
                    b.clear(shifted,m,'lower shoe slide '+k)
        for x in [0,1,3,6,10,20,35,50,75,90,115,130,150]:
            b.clear(move(deck,x,0,0),shoe,'deck slide')
            b.clear(move(riser,x,0,0),deck,'riser slide')
            b.clear(move(frame,*(tilt*x)),riser,'upper slide')
            b.clear(move(rail,*(tilt*x)),frame,'panel slide')
        rising=move(lid,0,0,.25)
        b.filled(base,b.box([.65,.65,1],[s*60,0,62]),'solid centre land')
        b.clear(lid,b.box([6,6,5],[s*61,0,60.5]),'no long-side centre hook')
        for x,y in [(61,-61),(61,61),(0,85.5)]:
            tooth=tm.boolean.intersection([rising,b.box([13,13,7],[s*x,s*y,61])])
            way=np.array([s,0,0] if x else [0,s,0])
            assert b.overlap(move(tooth,*(way*1.9)),base)>.20, ('lid overlap',x,y)
            b.clear(move(tooth,*(way*2.1)),base,'lid release')

def flex(p,angle=25):
    # First-order end displacement + rotation of each projecting tooth.
    # Assume a uniform cantilever with end load, end slope 3d/(2L).
    # Screen for pocket binding only. No force, strain or life prediction.
    plane=np.linalg.inv(p105.transform(angle,0))
    beam=p['Riser0']
    head=beam.copy().apply_transform(plane)
    frame=p['Frame'].copy().apply_transform(plane)
    rail=p['Rail0'].copy().apply_transform(plane)
    def sweep(name,root,length,travel,axis,way,leaf,seat,box,ctr):
        tip=tm.boolean.intersection([leaf,b.box(box,ctr)])
        assert tip.volume>0
        for delta in np.linspace(.05,travel,16):
            t=tm.transformations.rotation_matrix(1.5*delta/length,axis,root)
            t[:3,3]+=np.array(way)*delta
            m=tip.copy().apply_transform(t)
            b.clear(m,seat,f'{name} at {delta:.2f} mm')
        return m
    sweep('top',[-74,70.5,-1.65],31,2.3,[0,-1,0],[0,0,-1],head,frame,[7,13,10],[-74.25,70.5,4])
    sweep('bottom',[75,70.5,95.55],22,2.25,[0,-1,0],[0,0,1],beam,p['Carrier'],[7,13,10],[75.25,70.5,91])
    # The double-ended spring has zero slope at the centre under a
    # symmetric pull. Check the lug in both orientations during release.
    for i,s in enumerate([1,-1]):
        lug=tm.boolean.intersection([p['Shoe'+str(i)],b.box([7,14,5],[0,92.5*s,86])])
        assert lug.volume>100
        for delta in np.linspace(0,2,9):
            b.clear(move(lug,0,s*delta,0),p['Carrier'],'centre lug release')
        b.clear(move(lug,4,s*2,0),p['Carrier'],'centre lug withdrawn')
    rail_lug=tm.boolean.intersection([rail,b.box([7,7,4.2],[42,88.5,11.55])])
    assert rail_lug.volume>100
    for delta in np.linspace(0,2,9):
        b.clear(move(rail_lug,0,delta,0),frame,'rail lug release')
    for dx in (-5,5):
        b.clear(move(rail_lug,dx,2,0),frame,'rail lug withdrawn')
    for label,root,way,ctr,size in [
        ('lid',[65.6,-61,67],[1,0,0],[63,-61,62],[11,11.1,8]),
        ('end lid',[0,90.1,67],[0,1,0],[0,87.5,62],[11.1,11,8])]:
        tip=sweep(label,root,25,3.2,[0,0,1],way,p['Lid'],p['Case'],size,ctr)
        for lift in [1,4,8]:
            b.clear(move(tip,0,0,lift),p['Case'],label+' clear of rim')
    for x in [-47.65,28.35]:
        tip=sweep('shoe leg',[x,97.7,54],22,3.1,[1,0,0],[0,1,0],p['Shoe0'],p['Case'],[8.6,13,13],[x,92.5,53])
        assert tip.bounds[0,1]>88.65  # socket face plus 0.15 mm
        for dx in [1,4,8.25]:
            b.clear(move(tip,dx,0,0),p['Case'],'pulled tab clears socket')

def gauge_fits(parts,angle):
    """Bound end play from both sides of first contact, in each joint's own axes."""
    def stop(moving,seat,direction,limit,label):
        v=np.asarray(direction)
        b.clear(move(moving,*(v*(limit-.025))),seat,label+' running gap')
        assert b.overlap(move(moving,*(v*(limit+.025))),seat)>.002,label+' excess play'

    dx,dy,dz=np.eye(3)
    along,across,normal=p105.transform(angle,0)[:3,:3].T
    deck=parts['Carrier']
    frame=parts['Frame']
    rails=tm.util.concatenate([parts['Rail0'],parts['Rail1']])
    for i,sign in enumerate((1,-1)):
        shoe,riser,rail=(parts[k+str(i)] for k in ('Shoe','Riser','Rail'))
        stop(shoe,parts['Case'],sign*dx,.20,'case shoe')
        stop(shoe,parts['Case'],dz,.20,'case shoe lift')
        stop(shoe,parts['Case'],-dz,.16,'case shoe bearing')
        stop(deck,shoe,dx,.20,'carrier latch')
        stop(deck,shoe,dz,.30,'carrier lift')
        stop(riser,deck,dx,.22,'foot latch')
        stop(riser,deck,dz,.40,'foot lift')
        stop(frame,riser,normal,.45,'head lift')
        for s in (1,-1):
            stop(shoe,parts['Case'],s*dy,.16,'shoe lateral')
            stop(riser,deck,s*dy,.20,'foot lateral')
            stop(frame,riser,s*across,.20,'head lateral')
            stop(frame,riser,s*along,.22,'upper latch')
            stop(rail,frame,s*along,.20,'panel rail latch')
            stop(rail,frame,s*normal,.25,'rail vertical')
    # Nominal finished laminate and previous oversize trial envelope.
    # Test mating flats in panel coordinates to avoid false overlap from
    # rounding two large coplanar faces independently in the tilted pose.
    inv=np.linalg.inv(p105.transform(angle,0))
    rails.apply_transform(inv)
    panel=p105.rim()
    large=move(p105.rounded(224,149,12.7,22,26.1),*p105.CENTRE,0)
    for m,x,y,z in [(panel,1,.95,.8),(large,.5,.45,.30)]:
        b.clear(m,rails,'P105 seating')
        for sign in (1,-1):
            stop(m,rails,sign*dx,x,'P105 end return')
            stop(m,rails,sign*dy,y,'P105 edge')
        stop(m,rails,dz,z,'P105 capture')
    # Also fit with the guide rails pulled inward to their inner stops.
    for i,s in enumerate((1,-1)):
        b.clear(large,move(parts['Rail'+str(i)],0,-s*.25,0).apply_transform(inv),'panel at tight rail limit')
    cable=p105.cable(angle,0,c.SOLAR)
    for name in ('Frame','Riser0','Riser1','Rail0','Rail1','Lid','Carrier','Shoe0','Shoe1'):
        b.clear(cable,parts[name],name+' vs solar lead')


if __name__=='__main__':
    for name in ('B14','B16'):
        check_corners(load(name))
        check_holder(name)
    check_inlay()
    for angle in [45,15,25]:
        for name in ['B16','B14']:
            parts=check(name,angle)
            travel(parts,angle)
            flex(parts,angle)
            gauge_fits(parts,angle)
            print(name,angle,'passed fit, stops, slide samples, estimated tip sweeps and seated clearance limits')
