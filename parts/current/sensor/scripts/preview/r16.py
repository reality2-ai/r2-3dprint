"""Display-only board study. No drilling or fabrication output."""
from pathlib import Path
import json
from collections import defaultdict

import manifold3d as md
import numpy as np
import trimesh as tm

import build as b
import compact as c
import p105

# B16E2, board origin at the post pattern centre.
SEAT, TOP = c.PCB, c.PCB + 1.6
POSTS = list(b.PCB_MOUNTS.values())
CS = md.CrossSection


def slab(section, start, end):
    m = section.extrude(end-start).to_mesh()
    return tm.Trimesh(m.vert_properties[:, :3], m.tri_verts).apply_translation([0,0,start])


def outline(inset=0):
    # J15 relief spans PCB y=97.675..112.7 with 1 mm inside radii.
    relief=CS.square((14.65,13.025),center=True).offset(1+inset).translate((-39.175,-36.6875))
    return CS.square((55,105),center=True).offset(16-inset,md.JoinType.Round,2.0,384)-relief


def pads(d):
    return CS.batch_boolean([CS.circle(d/2,64).translate(xy) for xy in POSTS],md.OpType.Add)


def check_gap(case):
    # Project the shell above the seat. Each rounded outline is the inner
    # rectangle expanded by its radius. Test distances to the faces and arcs.
    vertices, faces, _ = tm.intersections.slice_faces_plane(
        case.vertices, case.faces, np.array([0.,0.,1.]), np.array([0.,0.,SEAT+.001]))
    first = vertices[faces,:2].reshape(-1,2)
    edges = vertices[np.roll(faces,1,axis=1),:2].reshape(-1,2)-first
    length2 = np.maximum((edges*edges).sum(1),1e-20)
    for r in (8,12,16):
        half = np.array([43.5,68.5])-r
        distance = np.linalg.norm(np.maximum(abs(first)-half,0),axis=1).min()
        for corner in np.array(list(b.corners(*half))):
            t = (((corner-first)*edges).sum(1)/length2).clip(0,1)
            distance = min(distance,np.linalg.norm(first+t[:,None]*edges-corner,axis=1).min())
        gap = distance-r
        print(f'R{r} projected board clearance {gap:.4f} mm')
        if r==16:
            np.testing.assert_allclose(gap,.974,atol=.0005)
        else:
            assert gap < 0


# Package envelopes use the front/back Fab rectangles and model heights from
# the same KiCad build. Omit silkscreen and test-point bodies. No ECAD nets.
DATA = json.loads(Path(__file__).with_name('b16e2.json').read_text())
box = b.box
join = tm.util.concatenate


def xy(x,y):
    return x-43.5,68.5-y


def components(data=DATA, *, b14=False):
    groups = defaultdict(list)
    def put(colour,mesh):
        groups[colour].append(mesh)
    for x,y,w,h,back,drill in data['pads']:
        if drill==3.2:
            continue
        for side in ([0,1] if drill else [back]):
            put('dcb366',box([w,h,.04],[*xy(x,y),SEAT-.02 if side else TOP+.02]))
    for x,y,u,v,w in data['tracks']:
        length=np.hypot(u-x,v-y)
        if length<.01:
            continue
        m=box([length,w,.012],[0,0,0])
        m.apply_transform(tm.transformations.rotation_matrix(np.arctan2(y-v,u-x),[0,0,1]))
        put('3174aa',m.apply_translation([*xy((x+u)/2,(y+v)/2),TOP+.006]))
    for ref,(px,py,theta,back,a,t,w,h,z) in data['items'].items():
        if not w or (not b14 and ref in ('J10','J15','J18')):
            continue
        x,y=xy(a,t)
        z=z or {'U60':1,'F1':.9}[ref]
        w,h=w-.1,h-.1
        def body(dx,dy,low,high,colour):
            put(colour,box([dx,dy,high-low],[x,y,SEAT-(low+high)/2 if back else TOP+(low+high)/2]))
        if b14 and ref=='U8':
            # Approximate shield and exposed PCB antenna end of WROOM-1.
            body(w,h,0,.7,'1f3538')
            put('bac4c7',box([w-1.6,h-7,z-.7],[x,y-3,TOP+(z+.7)/2]))
            for i in range(6):
                put('dcb366',box([.35,3.6,.04],[x-6+2.4*i,y+9.6,TOP+.72]))
                if i<5:
                    put('dcb366',box([2.4,.35,.04],[x-4.8+2.4*i,y+9.6+(-1)**i*1.625,TOP+.72]))
        elif b14 and ref in ('U13','U20'):
            name='LIS2DW12' if ref=='U13' else 'ADXL355'
            yield 'Board_'+name,box([w,h,z],[x,y,TOP+z/2]),'25333c' if ref=='U13' else 'b6bec7'
        elif b14 and ref=='J5':
            body(w,h,0,.5,'efe8d7')
            put('dcb366',b.cylinder(2,TOP+.5,TOP+z,x,y))
        elif b14 and ref in ('J6','J15'):
            # Vertical screw terminals on the submitted B14.
            body(w,h,0,z-.45,'228257')
            for i in range(4 if ref=='J6' else 3):
                sx,sy=xy(px if ref=='J6' else px-3.5*i,py-3.5*i if ref=='J6' else py)
                put('becad0',b.cylinder(2.6,TOP+z-.45,TOP+z,sx,sy))
                put('263441',box([2.4,.4,.03],[sx,sy,TOP+z+.01]))
        elif ref in ('U8','U10'):
            body(w,h,0,.7,'1f3538')
            body(w-1.6,h-2,.7,z,'bac4c7')
            for i in range(3):
                put('7b8992',box([w*.4-i, .28, .04],[x,y+2-i,TOP+z+.02]))
        elif ref in ('J13','J14'):
            body(w,h,0,2.5,'273847')
            if b14 and ref=='J13':
                for i in range(8):
                    put('e6bd68',box([.64,.64,z-2.5],[px-43.5+2.54*i,y,TOP+(z+2.5)/2]))
                continue
            for i in range(4 if ref=='J13' else 6):
                put('e6bd68',box([.64,.64,z-2.5],[x,68.5-py-2.54*i,TOP+(z+2.5)/2]))
        elif ref=='J6':
            # DB125-3.5-4P-GN-S. Keep the screw slots visible from above.
            # Entry faces and clamps follow the illustrative B16E2 J6 WRL.
            for i in range(4):
                cx,cy=xy(px,py+i*3.5)
                base=box([7.4,3.5,5.6],[cx-.2,cy,TOP+2.8])
                throat=box([2.1,2.6,3.6],[cx+2.6,cy,TOP+3.0])
                put('228257',tm.boolean.difference([base,throat]))
                put('234943',box([.1,2.55,3.5],[cx+1.6,cy,TOP+3.0]))
                upper=box([4.5,3.5,3],[cx-.9,cy,TOP+7.1])
                bore=b.cylinder(2.85,TOP+6.5,TOP+9,cx,cy)
                put('319763',tm.boolean.difference([upper,bore]))
                screw=b.cylinder(2.6,TOP+6.5,TOP+8.3,cx,cy)
                slot=box([.5,3,.7],[cx,cy,TOP+8.3])
                put('becad0',tm.boolean.difference([screw,slot]))
        elif ref.startswith('J'):
            # Open vertical sockets, including J9 and J17.
            shell=box([w,h,z],[x,y,TOP+z/2])
            cavity=box([w-1,h-1,z],[x,y,TOP+z*.85])
            put('efe8d7',tm.boolean.difference([shell,cavity]))
            for i in range(4 if ref in ('J9','J10','J17') else 2):
                d=i-1.5 if ref in ('J9','J10','J17') else i-.5
                put('d4a64a',box([.38,.38,z*.55],[x+(w-1.8)*d/3 if w>h else x,
                       y+(h-1.8)*d/3 if h>w else y,TOP+z*.625]))
        elif ref[0] in 'RC' and max(w,h)<5:
            body(w,h,0,z*.92,'bfcbce')
            body(w*(.64 if w>h else 1),h*(.64 if h>w else 1),.01,z,'b18d66' if ref[0]=='C' else '25333c')
        else:
            body(w,h,0,z,'424e5a' if ref[0]=='L' else '263441')
    for colour,meshes in groups.items():
        yield 'Board_Parts'+colour,join(meshes),colour
    if b14:
        return
    # J15 front USB-C mouth at the start of the left edge relief.
    x,y=xy(6.1,94)
    mouth=box([8.95,7.35,3.73],[x,y,TOP+1.865])
    slot=box([8.36,7,2.78],[x,y-.6,TOP+1.865])
    yield 'Board_J15',tm.boolean.difference([mouth,slot]),'c3cbd0'
    yield 'Board_Tongue',box([6.6,5.7,.67],[x,y-.55,TOP+1.865]),'1f323f'
    # J10 faces +X on the underside. Mouth 15.62 mm from its datum.
    x,y=xy(32+15.62,128.75)
    z=SEAT-11.45/2
    jack=box([17.9,15.2,11.45],[x-8.95,y,z])
    yield 'Board_J10',tm.boolean.difference([jack,box([14,12.8,8.8],[x-6.5,y,z]),
                  box([14,5.4,3],[x-6.5,y,z+3.9])]),'364757'
    yield 'Board_J10Pins',join([box([10,.44,.38],[x-6,y+(i-3.5)*1.02,z-4]) for i in range(8)]),'e6bd68'
    yield from fixed_j18()


# Y31 MKDS 1/2-3.81 on the original pads. The envelope follows the
# KiCad Fab outline at 180 degrees. Throats and screw recesses are visual.
J18_X,J18_Y=xy(46.445,4.79)
J18_FACE=J18_Y+3.6
J18_WIRE_Z=TOP+2.9
J18_TERMS=[('PV',J18_X-1.905,'db432f'),('GND',J18_X+1.905,'242a32')]


def fixed_j18():
    assert DATA['j18_mpn']=='1727010' and DATA['assembly']=='Y31'
    assert DATA['items']['J18'][:4]==[48.35,4.79,180,0]
    # Form the stepped face of the block, extruded across both poles.
    section=CS([np.array([[-3.7,0],[3.6,0],[3.6,5.4],[2.7,5.4],
                          [2.12,8.5],[-2.2,8.5],[-2.9,5.6],[-3.7,5.6]])])
    body=slab(section,-3.805,3.805)
    body.apply_transform(np.array([[0,0,1,J18_X],[1,0,0,J18_Y],
                                   [0,1,0,TOP],[0,0,0,1]]))
    cuts=[]
    for name,x,_ in J18_TERMS:
        cuts.extend([b.cylinder(3.05,TOP+5.7,TOP+9,x,J18_Y),
                     box([2.83,6,3.36],[x,J18_FACE-2.7,J18_WIRE_Z])])
        screw=b.cylinder(2.78,TOP+5.7,TOP+8.18,x,J18_Y)
        slot=box([3.2,.48,.65],[0,0,0])
        slot.apply_transform(tm.transformations.rotation_matrix(np.pi/4,[0,0,1]))
        slot.apply_translation([x,J18_Y,TOP+8.05])
        yield 'Board_J18Screw'+name,tm.boolean.difference([screw,slot]),'b8c0c2'
        # Dark recessed slot floors keep the screw drive legible with flat lighting.
        floor=b.cylinder(2.76,TOP+7.725,TOP+7.75,x,J18_Y)
        yield 'Board_J18Slot'+name,tm.boolean.intersection([floor,slot]),'384045'
        clamp=box([2.62,3.85,2.95],[x,J18_FACE-3.4,J18_WIRE_Z])
        throat=box([2.04,4.2,2.12],[x,J18_FACE-3.4,J18_WIRE_Z])
        yield 'Board_J18Clamp'+name,tm.boolean.difference([clamp,throat]),'b7a572'
        back=box([2.62,.16,2.95],[x,J18_FACE-5.47,J18_WIRE_Z])
        yield 'Board_J18Recess'+name,back,'28332f'
    yield 'Board_J18',tm.boolean.difference([body,*cuts]),'2d9959'


def radar_leads():
    # Trial 1.2 mm insulated leads. The radar end and colours are
    # illustrative. Fan out below the board and turn up outside its edge.
    x,y=xy(*DATA['items']['J6'][:2])
    for i,tint in enumerate(('e5bc3e','58b5d5','303840','c84a3a')):
        start=11-i*3
        end=y-i*3.5
        route=[(4,start,13.5),(4,start,35.5),(14,start,35.5),
               (34,end,35.5),(47.3,end,35.5),(47.3,end,TOP+3),
               (x+1.65,end,TOP+3)]
        yield f'RadarWire_J6_{i+1}',b.lead(np.array(route)/.3).apply_scale(.3),tint


def solar():
    # Approach from the right, in the gap between J18 and LoRa.
    # Turn towards -Y at the board edge, keeping both screw heads clear.
    wires=[]
    for name,x,colour in J18_TERMS:
        pv=name=='PV'
        lane,edge=(9.25,73.0) if pv else (11.85,70.95)
        y=39.1 if pv else 40.9
        z=J18_WIRE_Z
        path=np.array([(15,y,56),(lane,y,56),(lane,55,56),(lane,63,z+4 if pv else z),
                       (lane,edge,z+4 if pv else z),(x,edge,z),(x,J18_FACE+1.1,z),(x,J18_FACE+.2,z)])
        wire=b.lead(path/.425).apply_scale(.425)
        copper=b.end_axis(b.cylinder(.72,-4.8,.2),x,z,1,J18_FACE)
        for _,cx,_ in J18_TERMS:
            b.clear(wire,b.cylinder(3,TOP+8.2,85,cx,J18_Y),'J18 driver access')
        for other in wires:
            b.clear(wire,other,'J18 conductor separation')
        wires.append(wire)
        for n,m,_ in fixed_j18():
            b.clear(wire,m,name+' wire vs '+n)
            b.clear(copper,m,name+' core vs '+n)
        yield 'Lead_'+name,wire,colour
        yield 'Lead_Core'+name,copper,'c07c44'
    # Meet the external P105 jacket at the floor, then turn up past the PCB.
    yield 'Lead_Jacket',b.lead([(*c.SOLAR,0),(*c.SOLAR,12),(*c.SOLAR,22),
          (47,26,23),(47,26,43),(47,26,56),(47,40,56),(28,40,56),(15,40,56)], diameter=p105.CABLE_OD),'dd7136'


def line(points,d):
    t=tm.transformations.rotation_matrix(np.pi/2,[1,0,0])
    return b.lead(tm.transform_points(points,t)*4/d).apply_scale(d/4).apply_transform(t.T)


def export(case, add):
    check_gap(case)
    # An actual section of the factory floor with the P105 jacket.
    sample=tm.Scene()
    floor=tm.boolean.intersection([case,box([27,27,6],[*c.SOLAR,1])])
    add('Body_Floor',c.advance(floor,-c.SOLAR[0],-c.SOLAR[1]),'307e79',target=sample)
    for name,m,colour in c.gland_parts():
        add('Entry_'+name,m,colour,target=sample)
    add('Lead_Jacket',b.cylinder(p105.CABLE_OD,-36,16),'dd7136',target=sample)
    sample.export('solar-gland.glb',include_normals=False)
    np.testing.assert_allclose(sorted(POSTS),sorted(b.corners(37.5,48.5)))
    board = slab(outline()-pads(3.2),SEAT,TOP)
    np.testing.assert_allclose(board.extents,[87,137,1.6],atol=.001)
    b.clear(case,c.shift(board,.001),'R16 blank')
    fitted, compare = tm.Scene(), tm.Scene()
    add('Body_Base',case,'256564',target=fitted)
    for name,m,colour in c.hardware():
        add('Radar_'+name,m,colour,target=fitted)
    for name,m,colour in c.gland_parts():
        add('Entry_'+name,c.advance(m,*c.SOLAR),colour,target=fitted)
    tools = tm.util.concatenate([b.cylinder(7,TOP,92,*xy) for xy in POSTS])
    obstacles = [case,*[c.advance(m,*c.SOLAR) for _,m,_ in c.gland_parts()],b.cylinder(70,-22,32),tools]
    print('Area delta relative to B16E1',outline().area()-10762.3)
    wires = list(radar_leads())
    # Include the edge, all mounting tools and the actual radar housing.
    for name,m,colour in wires:
        for obstacle in [case,tools,board,*[part for _,part,_ in c.hardware()]]:
            b.clear(m,obstacle,name)
        add(name,m,colour,target=fitted)
    for i,(name,m,_) in enumerate(wires):
        for _,other,_ in wires[:i]:
            b.clear(m,other,name)
    for name,m,colour in components():
        add(name,m,colour,target=fitted)
    for name,m,colour in solar():
        for obstruction in obstacles+[c.shift(board,-.001)]+[wire for _,wire,_ in wires]:
            b.clear(m,obstruction,f"{name} vs {obstruction.bounds}")
        add(name,m,colour,target=fitted)
    # Same direct run as the default assembly. The interactive model
    # replaces this with the cable for the selected tilt and direction.
    add('Lead_Panel',p105.cable(25,0,c.SOLAR),'dd7136',target=fitted)
    # The comparison skin lies just above the R16 blank. It is excluded
    # from the installed assembly, the gap measurement and the lift control.
    old=CS([np.loadtxt(Path(__file__).with_name('b16e1-outline.csv'),delimiter=',')])
    np.testing.assert_allclose(old.area(),10762.3,atol=1)
    add('Legacy_B16E1',slab(old-pads(3.2),TOP,TOP+.03),'415975',target=compare)
    for dest,colour in [(fitted,'26609c'),(compare,'ec9130')]:
        add('Board_R16',board,colour,target=dest)
        add('Board_Pads',slab(pads(7)-pads(3.2),TOP+.03,TOP+.075),'edb454',metal=.45,target=dest)
        add('Board_Rings',slab(pads(8.5)-pads(8),TOP+.03,TOP+.065),'e4f2ef',target=dest)
    add('Board_Perimeter',slab(outline(1.2)-outline(1.45),TOP,TOP+.03),'93cce4',target=fitted)
    fitted.export('r16.glb',include_normals=False)
    compare.export('r16-compare.glb',include_normals=False)
