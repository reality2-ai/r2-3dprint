"""A3 dry fit, in mm. Plate U offset from 105, absolute V, D from the plate."""
from pathlib import Path
from functools import lru_cache
import json, os, subprocess, sys, tempfile
import numpy as np
import trimesh as tm

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import build as b
import compact as c
import pod as p
import clamp

move = c.advance
PRINT = ROOT/'stl/a3-pod'
# Component face and PCB outline are provisional. Use the shared plate taps.
def case_mesh():
    return tm.load_mesh(ROOT/'keyed/stl/B16.stl')

union,cut = tm.boolean.union,tm.boolean.difference
# The immutable PCB study has its own datum at U104. Its centreline
# now sits at U105 on the steel plate. Only the lug pattern changes.
LUGS = [(u-105,v) for u,v in b.POD_TAPS]
SEAT = -14
FACE = -16.5
# Snapshot of r2-pcbs / Bridge Vibration / concept / A3-slide.json.
FIT = json.loads((HERE/'vibration-a3.json').read_text())
D = FIT['jack_centre_ud'][1]
assert FIT['seat_v']==SEAT and np.isclose(D,8.2-1.3+9)
PAD, SCREW = 11, 16  # Bearing plane and under-head length.
BODY, WIDTH = 14.25, 44
SHOULDER = 9.8  # Below the keeper and both lower driver sweeps.
RIM = FACE-17


def wall(w,v0,v1,d0,d1,x=0):
    return b.box([w,v1-v0,d1-d0],[x,(v0+v1)/2,(d0+d1)/2])


def axial(d,v0,v1,x,z):
    return move(p.turn(p.cyl(d,v0,v1),0,-90),x,0,z)


def world(m):
    return p.pod(move(m,0,-42,0))


def board():
    points = np.array(FIT['outline_uv'],float) - [104,0]
    return p.slab(p.CS([points[::-1].copy()]), *FIT['board_d'])


def jack(centre):
    # Flange, conservatively boxed rear body and open nose. No tail pin detail.
    return cut([union([wall(30.3,SEAT,-11.5,centre-9,centre+9),
                       wall(19.05,-12,5.92,8.2,centre+9),
                       *[wall(5,SEAT,-.33,8.2,centre+8,s*12) for s in (-1,1)],
                       wall(16,-22.9,-13.9,centre-7,centre+7)]),
                wall(12.6,-23,-10,centre-5.9,centre+5.9)])


@lru_cache(maxsize=1)
def warning():
    # Same outlined strokes as the clipped B16. Local +Z points out of the skirt.
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'label.scad'
        src.write_text(f"use <{ROOT}/src/sensor_warning.scad>\nsensor_warning(.4);\n")
        out=src.with_suffix('.stl')
        subprocess.run([os.environ.get('OPENSCAD','openscad'),'--hardwarnings',
                        '--export-format','binstl','-o',out,src],check=True)
        label=tm.load_mesh(out)
    assert label.is_volume and label.body_count==25
    return move(label,0,(RIM+FACE)/2,32.4)


def rounded(w, v0, v1, d0, d1, r, x=0):
    return move(p.slab(p.rect(w,v1-v0,r),d0,d1),x,(v0+v1)/2,0)


def floor():
    # The independent floor seal is a single closed loop around the entire
    # RJ45 flange. Its recess faces up in the print. Stops seat at V=-14.
    def rim(width, back, front, radius, base, top):
        section = p.rect(width,front-back,radius)
        return move(p.turn(p.slab(section,-top,-base),0,90),0,0,(front+back)/2)
    groove = cut([rim(36.6,2.1,29.45,2.4,SEAT-.55,SEAT+.1),
                  rim(33.4,3.7,27.85,.8,SEAT-.6,SEAT+.2)])
    cap = cut([rim(38,1.75,29.9,2.75,FACE,SEAT),groove,
               wall(16.55,FACE-1,SEAT+1,D-7.275,D+7.275),
               *[axial(3.2,FACE-1,SEAT+1,s*12,D-s*4.5) for s in [-1,1]]])
    seal = tm.boolean.intersection([groove,wall(40,FACE,SEAT,0,32)])
    assert seal.is_volume and seal.body_count==1 and seal.euler_number==0
    return cap,seal


def pulse():
    # Original A2 vibration mark, centred above the sensor seat at V42.
    points=[(-10,0),(-6,0),(-5,2),(-3,-3),(0,4),(2,-3),(4,1),(5,0),(10,0)]
    dots=[p.CS.circle(.55,36).translate((u,42+v)) for u,v in points]
    stroke=p.CS()
    for a,bend in zip(dots,dots[1:]):
        stroke+=(a+bend).hull()
    return p.slab(stroke,BODY-.6,BODY+.2)


def sleeve():
    # A single rounded rectangle from the closed roof to the drip edge.
    # Only the jack needs extra depth. End that step below the keeper,
    # with a sloping top edge to shed water. Print with the back down.
    blank = rounded(WIDTH,RIM,70,0,32.4,3)
    profile = p.CS([np.array([[RIM-1,-1],[73,-1],[73,BODY],
                              [SHOULDER,BODY],[SHOULDER,29.4],
                              [SHOULDER-4,33.4],[RIM-1,33.4]])])
    # Map the V,D profile to the side of the housing and extrude across U.
    along_u = p.slab(profile,-23,23).apply_transform(
        [[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
    shell = tm.boolean.intersection([blank,along_u])
    # Screw columns are solid and isolated from the slide channel.
    holes = [p.cyl(d,lo,BODY+1,x,y) for x,y in LUGS
             for d,lo in ((3.4,-1),(6.6,PAD))]
    # A 19 mm board moves straight up on the two outside strips.
    # Leave 0.25 mm on each edge and 0.2 mm each face for the slide.
    # At the sensor end the rails tighten and the rear seat becomes solid.
    ways=[wall(19.5,7,56.6,6.4,8.4,-.5),
          wall(17.4,7,56.6,8.25,11.65,-.5),
          wall(17,7,31,4.8,6.6,-.5)]
    shell=cut([shell,*holes,*ways,
               wall(32.4,SEAT-.1,8.6,4,26.9),
               wall(38.6,RIM-1,SEAT,1.45,30.2),
               wall(16,RIM-1,-19,-1,2)])
    # Reduce running clearance only where it matters for vibration coupling.
    lands=[wall(19.5,31,56.6,6.2,6.51,-.5)]
    for s in (-1,1):
        lands.append(wall(1.15,31,56.6,8.29,8.6,-.5+s*9.275))
    shell=union([shell,*lands])
    # The slots and release ledges are entirely below the gasket face.
    slots=[]
    for s in (-1,1):
        for z in (10,21):
            # End each 1.2 mm release slot with a half-round at the
            # original limit. Leave the full 2.5 mm skirt below it.
            end = p.turn(p.cyl(1.2,-3.5,3.5),1,90)
            slots.append(union([wall(7,-30.4,-16.1,z-.6,z+.6,s*21),
                                move(end,s*21,-30.4,z)]))
        slots.append(wall(7,-16.5,-15.7,9.4,21.6,s*21))
    shell=cut([shell,*slots])
    for s in (-1,1):
        # 1 mm overlap under the floor with a tapered entry for snapping in.
        section = p.CS([np.array([[18,-16.5],[18,-17.3],[19.6,-20.5],[19.6,-16.5]])])
        hook = p.slab(section,11,20)
        tab = wall(1.5,-22,-18,11,20,22.5)
        if s<0:
            hook,tab=[m.apply_scale([-1,1,1]) for m in (hook,tab)]
        shell=union([shell,hook,tab])
    label=warning()
    lo,hi=label.bounds
    assert FACE-hi[1]>1.8 and lo[1]-RIM>1.8 and 19-hi[0]>2
    shell=cut([shell,label,pulse()])
    # Check the full area behind the engraving over the slide channel.
    b.filled(shell,wall(21.2,38.4,46.6,11.65,BODY-.6),'2 mm pulse floor')
    b.filled(shell,wall(33,lo[1],hi[1],30.2,31.999),'skirt warning wall')
    assert shell.is_volume and shell.body_count==1
    return shell


def assembly():
    cap,seal=floor()
    result={'Shell':sleeve(),'Floor':cap,'Seal':seal,'PCB':board(),'Jack':jack(D)}
    for name,m,_ in p.sensor_board():
        result[name]=move(m,0,42,0)
    for i,(x,y) in enumerate(LUGS):
        result['M3_'+str(i)]=move(p.socket_cap(3,SCREW),x,y,PAD)
    return result


def check_slide(items):
    """Conservative swept boxes from below the skirt to the registered floor."""
    shell = items['Shell']
    # Verify the complete swept board channel and the two limited-travel
    # features at the wider end. Include full side play in component checks.
    slide = FIT['slide']
    side, depth = slide['side_play'], slide['depth_play']
    assert FIT['rail_u'] == [[93.75,94.8],[112.2,113.25]]
    assert FIT['rail_v'] == [8.6,56.6]
    assert slide['channel_vvdd'] == [[8.6,31,6.4,8.4],[31,56.6,6.51,8.29]]
    assert (side,depth,slide['front_rail_overlap']) == (.25,.09,.8)
    d0,d1 = FIT['board_d']
    b.clear(shell,wall(19+2*side,RIM-1,56,d0-depth,d1+depth,-.5),'full board slide')
    envelopes = FIT['top_boxes_uuvvdd']
    assert len(envelopes)==39
    left,right = FIT['rail_u']
    rail_gap = min(min(u-left[1],right[0]-v) for u,v,*_ in envelopes.values()) - side
    front_gap = 11.65 - max(box[-1] for box in envelopes.values()) - depth
    assert np.isclose(rail_gap,slide['minimum_rail_gap']) and rail_gap > 0
    assert np.isclose(front_gap,slide['minimum_front_gap']) and front_gap > 0
    print(f'Padded feature gaps at full play: rail {rail_gap:.2f}, front {front_gap:.2f} mm')
    for label,(u,v,_,end,lo,hi) in envelopes.items():
        b.clear(shell,wall(v-u+2*side,RIM-1,end,lo-depth,hi+depth,(u+v)/2-104),label+' sweep')
    for u,v,_,end,lo,hi in [FIT['tail_keepout_uuvvdd'], *FIT['jack_front_keepouts_uuvvdd']]:
        b.clear(shell,wall(v-u+2*side,RIM-1,end,lo-depth,hi+depth,(u+v)/2-104),'jack/tail sweep')
    # Outside the closed seal, the two cantilevers spring outwards for
    # fitting and removal. Check geometric travel, not release force.
    released = shell.copy()
    x,y,z = released.vertices.T
    tabs=(abs(x)>17.9)&(z>9.5)&(z<21.5)&(y<=FACE)&(y>-31)
    t=np.clip((y+31)/(31+FACE),0,1)
    x[tabs]+=np.sign(x[tabs])*1.6*(t*t*(1.5-.5*t))[tabs]
    assert released.is_volume
    for sign in (-1,1):
        catch = wall(2,FACE-.6,FACE,11,20,sign*18)
        b.blocked(catch,shell,'cap hook')
    b.blocked(move(items['Floor'],0,-.5,0),shell,'floor captured')
    # A rectangular swept gauge includes all corners of the moving floor.
    b.clear(wall(38,RIM-1,SEAT,1.75,29.9),released,'released floor passage')
    b.filled(shell,move(items['Seal'],0,.55,0),'seal seating land')
    b.filled(shell,wall(32.4,SEAT,8.6,0,3.95),'integral lower back')
    b.filled(shell,wall(19.5,8.6,56.6,0,4.7,-.5),'integral upper back')
    b.filled(shell,wall(19.5,56.6,58,0,13.75,-.5),'solid roof')
    # Retain material between each fastener and the board, even at the
    # counterbore. Each cap sits below the face and bears on 11 mm of ASA.
    assert PAD+3 < BODY and SCREW-PAD == 5
    for x,y in LUGS:
        ring = c.annulus(9,3.45,.01,PAD-.01)
        b.filled(shell,move(ring,x,y,0),'solid M3 column')
        b.filled(shell,move(c.annulus(9,6.65,PAD,BODY-.01),x,y,0),'isolated M3 recess')
        b.clear(shell,p.cyl(6.5,PAD+.01,85,x,y),'cap insertion')
    print('Board, 39 feature envelopes, jack, seal, cap release and continuous back passed')


def screen(items):
    from itertools import combinations
    for (n,m),(q,v) in combinations(items.items(),2):
        if n.startswith(('ADXL','LIS')) and q.startswith(('ADXL','LIS')):continue
        b.clear(m,v,n+' vs '+q)
    for n,m in items.items():
        for x,y in LUGS:
            b.clear(m,p.cyl(10,BODY+.01,85,x,y),'driver vs '+n)
    fixed={n:world(m) for n,m in items.items()}
    def gauge(m,label):
        for n,ref in fixed.items():
            b.clear(ref,m,label+' vs '+n)
    gauge(b.end_axis(p.cyl(6.5,-81,219),-82,c.LOCK_Z),'keeper sweep')
    for u,v in b.BRIDGE_HOLES:
        if u!=105:gauge(clamp.along_x(p.cyl(18,p.PLATE,p.PLATE+8),u-105,v-10.4),'anchor')
    for s in [-1,1]:
        for dx in (0,-clamp.RELEASE):
            gauge(move(clamp.strip(s*37.5),dx,0,0),'strip')
            for y in clamp.CENTRES:
                gauge(move(clamp.nut(s*37.5,y),dx,0,0),'nut')
    print('Fit, keeper, anchors, clamps and drivers clear',flush=True)



def lower_tool(s,stop):
    # Same solid Ø32 head, 4 × 14 × 120 handle as clamp.tool.
    # Rotate from vertically down to the outside, around each driven stud.
    y,z=s*37.5,clamp.CENTRES[0]
    x=clamp.FRONT-5.5
    head=clamp.along_x(p.cyl(32,x-2,x+2),y,z)
    handle=b.box([4,14,120],[x,y,z-60])
    sweep=[handle.copy().apply_transform(tm.transformations.rotation_matrix(
        np.deg2rad(s*a),[1,0,0],[0,y,z])) for a in range(stop+1)]
    return union([head,tm.util.concatenate(sweep).convex_hull])


def tool_and_access(items):
    case=case_mesh()
    sight=world(wall(33,RIM+1.8,FACE-1.8,32.41,260))
    b.clear(sight,case,'warning visibility')
    for name,m in items.items():
        b.clear(sight,world(m),'warning visibility '+name)
    studs=c.shift(b.welded_bolts(),-c.DROP)
    heads=c.shift(b.bridge_heads('welded-plate'),-c.DROP)
    # The old centred swing hits the skirt and 36 degrees hits the case.
    for s in [-1,1]:
        for dx in [-clamp.TAKEUP,-clamp.TAKEUP-clamp.RELEASE]:
            for high in [True,False]:
                tool=move(clamp.tool(s,high),dx,0,0)
                if not high:
                    assert b.overlap(world(items['Shell']),tool)>0
                    assert b.overlap(move(lower_tool(s,36),dx,0,0),case)>0
                    tool=move(lower_tool(s,24),dx,0,0)
                for i,ob in enumerate((heads,case,move(case,-clamp.TAKEUP,0,0))):
                    b.clear(tool,ob,'tool vs adjacent hardware '+str(i))
                # The tool head is a solid sweep that encloses the driven stud.
                exclusion=b.box([70,20,20],[-75,s*37.5,clamp.CENTRES[int(high)]])
                b.clear(tool,cut([studs,exclusion]),'adjacent stud')
                for other in (-1,1):
                    for z in clamp.CENTRES:
                        if other==s and z==clamp.CENTRES[int(high)]:continue
                        b.clear(tool,move(clamp.nut(other*37.5,z),dx,0,0),'adjacent nut')
                for name,m in items.items():
                    b.clear(tool,world(m),'spanner vs '+name)
    thumb=wall(14,RIM-5,-23.4,0,D-3)
    for name in ['Shell','Floor','Jack']:
        b.clear(thumb,items[name],'rear latch access '+name)
    print('Outward spanner and latch access gauges passed',flush=True)


def lift():
    # Sweeping the fixed envelope down is equivalent to lifting the case.
    case=case_mesh()
    for dx in [-clamp.TAKEUP,0]:
        for probe in (wall(45,-130,70,0,17),wall(55,-180,SHOULDER,0,32.4)):
            b.clear(move(case,dx,0,0),world(probe),'lift sweep')
    print('Clipped B16 vertical lift clear')


# Lock the orientation and origin for both printer projects and every viewer.
# The skirt faces down in use. Only the floor rotates to print flat.
STEMS = {'Shell':'a3-shell','Floor':'a3-floor'}
REMOTE = (p.PLATE+D,0,-51-10.4)


def print_meshes(items):
    for name,stem in STEMS.items():
        m = items[name].copy()
        if name=='Floor':
            p.turn(m,0,90)
        m.apply_translation([0,0,-m.bounds[0,2]])
        assert m.is_volume and m.body_count==1
        yield stem,m


def plug():
    # Simplified plug and latch gauge, with the release on the bridge side.
    yield 'Jumper_A3Plug',wall(11.7,-34,-11,D-4,D+4),'96bbc2'
    yield 'Jumper_A3Latch',union([wall(4,-30,-23.3,D-7,D-3.8),
                                  wall(4,-38,-27,D-7,D-5.8)]),'e5b961'
    yield 'Jumper_A3Boot',union([axial(10,-47,-34,0,D),axial(7,-51,-46,0,D),
                                 *[axial(11,i,i+1,0,D) for i in (-46,-43,-40,-37)]]),'364c5c'
    yield 'Jumper_A3Pins',tm.util.concatenate([wall(.5,-21,-12,D+4,D+4.2,(i-3.5)*1.02)
                                                for i in range(8)]),'e3b569'


def check_plug(items):
    for name,m,_ in plug():
        for obj in ('Floor','Jack','Shell','Seal'):
            for off in (0,-2,-6,-12,-24,-40):
                b.clear(move(m,0,off,0),items[obj],name+' withdrawal vs '+obj)


def units():
    parts=assembly()
    labels={'Shell':('Pod_Sleeve','287975'),
            'Floor':('Hood_Cap','e6dabe'),'Seal':('Gasket_Pod','e99848'),
            'PCB':('Sensor_PCB','126a55'),'Jack':('PodPort_A3Jack','8f9fa8')}
    for name,m in parts.items():
        label,col=labels.get(name,(name,'d4d4cf' if name.startswith('ADXL') else '2a3942'))
        if name.startswith('M3_'):
            label,col='Lugs_M3'+name[-1],'bcc8d0'
        yield label,move(m,0,-42,0),col
    # Mechanical envelopes for the trial top-side layout. The two sensor
    # package models above already occupy U1 and U2.
    features=[]
    for name,(u0,u1,v0,v1,d0,d1) in FIT['top_boxes_uuvvdd'].items():
        if name in ('U1','U2'):
            continue
        features.append(wall(u1-u0,v0-42,v1-42,d0,d1,(u0+u1)/2-104))
    yield 'Sensor_Features',tm.util.concatenate(features),'b7ae97'
    for s in (-1,1):
        # #4-40 mounting head envelopes only. Verify the casting before fit.
        yield 'CapFix_Jack'+str(s),move(axial(5.25,FACE-1.6,FACE,s*12,D-s*4.5),0,-42,0),'b5c2ca'
    contacts=tm.util.concatenate([wall(.45,-20,-12,D+4.25,D+4.8,(i-3.5)*1.02)
                                  for i in range(8)])
    yield 'PodPort_Contacts',move(contacts,0,-42,0),'f4bf45'


def export(study,plate,add):
    bores=[p.pod(p.cyl(3.02,-9,1,x,y-42)) for x,y in LUGS]
    for x,y in LUGS:
        b.clear(plate,p.pod(p.cyl(2.47,-9,1,x,y-42)),'A3 mounting pilot')
    plate=cut([plate,*bores])
    add('Bracket_Plate',plate,'485c70',target=study)
    scene=tm.Scene()
    for n,m in study.geometry.items():
        if n.startswith(('Bracket_','Pin_','Lock_')):
            scene.add_geometry(m.copy(),node_name=n,geom_name=n)
    for name,m,col in units():
        part=p.pod(m)
        b.clear(part,plate,name+' vs plate')
        add(name,part,col,target=study)
        add(name,part,col,target=scene)
    scene.export('a3-pod.glb',include_normals=False)
    scene.delete_geometry('Pod_Sleeve')
    scene.export('a3-open.glb',include_normals=False)


if __name__=='__main__':
    items=assembly()
    screen(items)
    check_slide(items)
    lift()
    tool_and_access(items)
    check_plug(items)
    PRINT.mkdir(exist_ok=True)
    for stem,mesh in print_meshes(items):
        mesh.export(PRINT/(stem+'.stl'))
        print(stem,mesh.extents)
