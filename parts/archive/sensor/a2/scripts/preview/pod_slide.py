"""A2 slide-in pod. Local X across plate, Y up, Z out."""
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import numpy as np
import trimesh as tm
import build as b
import compact as c
import clamp
import pod as p
from pod import CS, slab, box, cyl, rect, turn, move, cut, union, join

# Plate drawing coordinates relative to the centre of the A2 PCB.
LUGS = [(u-104,v-42) for u,v in b.POD_TAPS]
FACE = -14.15
CAP = FACE-3.3
EAR = 3.2
SEAT = p.PCB_SEAT
FAST = (-18.3,18.3)
STL = b.STL/'a2-pod'
NAMES = ("a2-slide-body","a2-slide-cap","a2-slide-key")


def across(profile,lo,hi):
    """An X,Z profile swept between two heights on the bridge."""
    return turn(slab(profile,-hi,-lo),0,90)


def axial(d,lo,hi,x=0,z=10):
    return move(turn(cyl(d,lo,hi,n=80),0,-90),x,0,z)


def gasket(outset=0):
    outer=rect(32.2,11.9,1.1).translate((0,10))
    inner=rect(28.8,8.25,.55).translate((0,9.9))
    return (outer-inner).offset(outset,quality=48)


def shell(pilots=True):
    # The entire perimeter extends below the gasket. The two end
    # screws bear on the inset cap outside the sealed perimeter.
    body=across(rect(44.8,17.8,2).translate((0,8.9)),-19.4,19)
    rear=rect(44.8,38.4,1.6).translate((0,-.2))
    for sign in (-1,1):
        for y in (-22.2,21.5):
            rear+=rect(12.8,16.8,4.2).translate((sign*16,y))
    # Blend the inside corners at the four roots.
    rear=rear.offset(2.4,quality=64).offset(-2.4,quality=64)
    body=union([body,slab(rear,0,EAR)])
    recess=across(rect(42.5,13.2,1).translate((0,9.9)),-20,FACE)
    # Board edges run on two solid lands. A roof chamfer shortens the
    # unsupported span and keeps the guide lips off the populated area.
    aperture=CS([np.array([[-14.25,6.6],[-8.2,6.6],[-8.2,5.8],[8.2,5.8],
        [8.2,6.6],[14.25,6.6],[14.25,9.6],[12.65,9.6],[12.65,10.6],
        [9.45,13.8],[-9.45,13.8],[-12.65,10.6],[-12.65,9.6],[-14.25,9.6]])])
    voids=[recess,across(aperture,FACE-.1,14.15)]
    voids.extend(cyl(3.4,-1,5,x,y) for x,y in LUGS)
    voids.extend(axial(2.65 if pilots else 3.02,FACE-.1,FACE+7.5,x) for x in FAST)
    # Recess the original pulse in the flat face. Rounded stroke ends
    # leave a 3.4 mm minimum roof above the PCB channel.
    pulse=[(-10,0),(-6,0),(-5,2),(-3,-3),(0,4),(2,-3),(4,1),(5,0),(10,0)]
    dots=[CS.circle(.55,36).translate(pt) for pt in pulse]
    stroke=CS()
    for a,bend in zip(dots,dots[1:]):
        stroke+=(a+bend).hull()
    voids.append(slab(stroke,17.2,18))
    body=cut([body,*voids])
    b.filled(body,slab(stroke,13.81,17.19),'pulse floor')
    # Only the leading pair of holes locates. Lift the board 0.8 mm
    # during insertion, lower onto both rises, then fit the two keys.
    bumps=[]
    for x in (-11,11):
        bump=tm.creation.revolve([(0,6.5),(1.2,6.5),(1.2,6.6),(.85,7.02),
                                  (.56,7.2),(0,7.2),(0,6.5)],sections=48)
        bumps.append(move(bump,x,11))
    return union([body,*bumps])


def end_cap(pilots=True):
    face=across(rect(41.6,12.5,1).translate((0,9.9)),CAP,FACE)
    # Round gland seat. Flatten beneath keeper and ramp back to the
    # full diameter only below the pin. Keep the mounting ears clear.
    neck=axial(19.5,-34,CAP+.1)
    profile=CS([np.array([[-35,0],[-23,0],[-19.6,3.55],[-17,3.55],[-17,16.05],[-19.6,16.05],
                          [-21.5,17.7],[-28,17.7],[-31,20],[-35,20]])])
    limits=slab(profile,-12,12).apply_transform([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
    neck=tm.boolean.intersection([neck,limits])
    # Trial drill stock. Finish for the measured gland before installing.
    holes=[axial(10.5 if pilots else 12.6,-35,-27.9),
           axial(9,-28,-16),axial(8,-17,-13),
           across(gasket(.12),FACE-.6,FACE+.2)]
    holes.extend(axial(3.4,CAP-.1,FACE+.1,x) for x in FAST)
    # Funnel from the jacket up to the solder row, retaining a solid
    # flange around the opening for the seal.
    holes.append(join([box([17,1,6.6],[0,FACE-.3,9.9]),
                       box([7,1,6.6],[0,-26,9.9])]).convex_hull)
    return cut([union([face,neck]),*holes])


def key():
    # Matched edge packer. A short taper eases it into the track.
    return slab(CS([np.array([[-13.95,8.2],[13.95,8.2],[13.95,8.8],
        [12.65,9.5],[-13.95,9.5]])]),-.625,.625).apply_transform(
        [[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])


def units():
    yield 'Pod_Sleeve',shell(False),'287975'
    yield 'Hood_Cap',end_cap(False),'e1e3db'
    yield 'Gasket_Pod',across(gasket(),FACE-.6,FACE),'eaa735'
    for i,(x,y) in enumerate(LUGS):
        yield f'Lugs_M3{i}',move(p.socket_cap(3,10),x,y,EAR),'b6c3cc'
    for i,x in enumerate(FAST):
        yield f'CapFix_M3{i}',move(turn(p.socket_cap(3,10),0,90),x,CAP,10),'a8b8c5'
    for i,x in enumerate((-13.35,13.35)):
        yield f'Keys_Side{i}',move(key(),x),'d88733'
    yield from p.sensor_board()
    for name,m,tint in c.gland_parts():
        if name=='Locknut': continue
        if name!='Washer': m=cut([m,cyl(6.2,-25,8)])
        yield 'PodPort_'+name,move(turn(m.copy(),0,-90),0,-34,10),tint
    yield 'PodPort_Jacket',axial(5.8,-70,-27),'e28430'
    pins=np.arange(-7,8,2)
    for i,(u,col) in enumerate(zip(pins,['f4ebce','e56529','ceeace','368665','669bc6','e1f1f8','af7549','714939'])):
        w=10+(.6 if i%2 else -.6)
        wire=turn(p.cable([(u*.265,-w,-27),(u*.265,-w,-25),(u,-10.4,-15.1),
                      (u,-10.4,-12.4),(u,-8.8,-12.4)],.89),0,-90)
        yield f'Wires_Core{i}',wire,col
    yield 'Wires_Pins',join([cyl(.55,6,8.8,x,-12.4) for x in pins]),'c69c53'


def prints():
    # Stand the cap on its seal face, with the gland pointing up.
    # Print the key on its long flat bottom, twice.
    pieces=[shell(),turn(end_cap(),0,-90),key()]
    for name,m in zip(NAMES,pieces):
        assert m.body_count==1 and m.is_volume,name
        yield name,move(m,z=-m.bounds[0,2])


def extras():
    import ezdxf
    doc=ezdxf.new('R2010',units=ezdxf.units.MM)
    doc.layers.add('A2_TRIAL_MM')
    loops=gasket().to_polygons()
    assert len(loops)==2
    for loop in loops:
        doc.modelspace().add_lwpolyline(loop,close=True,dxfattribs={'layer':'A2_TRIAL_MM'})
    doc.set_modelspace_vport(30,center=(0,10))
    doc.saveas(b.ROOT/'fabrication/a2-slide-seal-trial.dxf')


def build_prints():
    STL.mkdir(parents=True, exist_ok=True)
    import h2s
    with TemporaryDirectory(dir=Path.home()) as tmp:
        d=Path(tmp)
        path=subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
        profiles=Path(path.strip())/'files/share/BambuStudio/profiles/BBL'
        for name,m in prints():
            m.export(d/(name+'.stl'))
            h2s.write_project(d/name,profiles,d,name,False)
            project=d/name/(name+'.3mf')
            h2s.verify(project,d,profiles)
            print(h2s.inspect_slice(d/name,name),flush=True)
            shutil.copyfile(d/(name+'.stl'),STL/(name+'.stl'))
            shutil.copyfile(project,h2s.OUT/'r16'/project.name)


def check(items,study):
    from itertools import combinations
    board={'Sensor','ADXL355','LIS2DW12'}
    shell=items['Pod_Sleeve']
    for (n,m),(o,h) in combinations(items.items(),2):
        if n.split('_')[0] in board and o.split('_')[0] in board: continue
        if {n,o}=={'Sensor_Tracks','Wires_Pins'}: continue  # soldered
        b.clear(m,h,n+' vs '+o)
    b.filled(shell,across(gasket(),FACE+.01,FACE+.2),'sleeve seal land')
    b.filled(items['Hood_Cap'],across(gasket(),FACE-.8,FACE-.61),'cap seal land')
    b.filled(items['Hood_Cap'],move(turn(p.ring(18,12.7,0,.5),0,-90),0,-34,10),'gland washer')
    # Sweep a rectangular PCB blank above the locating bumps. The two
    # top holes must accept the bumps when lowered onto the seating rails.
    for envelope in [box([28,58,1.6],[0,-15,8.2]),
                     box([24.8,58,1.5],[0,-15,9.75]),
                     box([15,58,2.6],[0,-15,10.3]),
                     box([15,58,.6],[0,-15,7.1])]:
        b.clear(envelope,shell,'board insertion')
    for drop in np.arange(0,.81,.1):
        b.clear(move(items['Sensor_PCB'],z=drop),shell,'board locating')
    for s in (-1,1):
        b.clear(box([1.25,58,1.3],[s*13.35,-15,8.85]),shell,'key travel')
        b.blocked(move(items['Sensor_PCB'],x=.85*s),shell,'hole registration')
    for x,y in LUGS:
        driver=cyl(10,EAR+3.01,75,x,y)
        for n,m in items.items(): b.clear(m,driver,'plate tool vs '+n)
    for x in FAST:
        for n,m in items.items(): b.clear(m,axial(5.5,-80,CAP-3.01,x),'cap tool vs '+n)
    # Screen full envelopes against the working bracket and its release travel.
    fixed={n:p.pod(m) for n,m in items.items()}
    def gauge(probe,label):
        for n,m in fixed.items(): b.clear(m,probe,label+' vs '+n)
    for n,m in study.geometry.items():
        if not n.startswith(('Bracket_','Pin_','Lock_','Body_Shell')):continue
        ref=turn(m.copy().apply_scale(1000),0,90)
        if n=='Body_Shell':
            for dx in (0,-clamp.TAKEUP):
                b.clear(box([20,44.8,240],[p.PLATE+10,0,45]),move(ref,dx),'case lift')
        elif n!='Bracket_Plate':
            gauge(ref,n)
            if n.startswith(('Bracket_Strip','Bracket_Nut')):gauge(move(ref,-clamp.RELEASE),n+' open')
    gauge(b.end_axis(cyl(6.5,-81,219),-82,c.LOCK_Z),'keeper')
    for side in (-1,1):
        for high in (True,False):
            for dx in (-clamp.TAKEUP,-clamp.TAKEUP-clamp.RELEASE):
                gauge(move(clamp.tool(side,high),dx),'spanner')
    for u,v in b.BRIDGE_HOLES:
        if u!=104:gauge(clamp.along_x(cyl(18,p.PLATE,p.PLATE+8),u-104,v-10.4),'anchor')
    print('A2 slide pod passed assembly, seating, gland, seal, tools, keeper and lift checks')


def export(study,plate,add):
    items=list(units())
    check({n:m for n,m,t in items},study)
    # Both steel plates and the printed fixtures use the same four
    # centres. Replace tap drills by nominal thread envelopes for fit.
    for x,y in LUGS:
        b.clear(plate,p.pod(cyl(2.47,-9,1,x,y)),'A2 plate pilot')
    plate=cut([plate,*[p.pod(cyl(3.02,-9,1,x,y)) for x,y in LUGS]])
    add('Bracket_Plate',plate,'485c70',target=study)
    scene=tm.Scene()
    for n,m in study.geometry.items():
        if n.startswith(('Bracket_','Pin_','Lock_')):
            scene.add_geometry(m.copy(),node_name=n,geom_name=n)
    for n,m,col in items:
        part=p.pod(m)
        b.clear(part,plate,n+' vs plate')
        add(n,part,col,target=scene)
        add(n,part,col,target=study)
    scene.export('a2-slide.glb',include_normals=False)
    # Display-only section through the front lips. Keep the cut out of
    # the fitted GLB and the three printable solids.
    scene.delete_geometry('Pod_Sleeve')
    opened=tm.boolean.intersection([shell(False),box([60,80,10],[0,0,2.55])])
    add('Pod_Section',p.pod(opened),'287975',target=scene)
    scene.export('a2-slide-open.glb',include_normals=False)


if __name__=='__main__':
    extras()
    build_prints()
