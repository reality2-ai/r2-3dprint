"""A3 dry fit, in mm. U offset from 104, absolute V, D from the plate."""
from pathlib import Path
from functools import lru_cache
import os, subprocess, sys, tempfile
import numpy as np
import trimesh as tm

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'current'/'sensor'
sys.path.insert(0,str(ROOT/'keyed'))
from check import b, c, pod as p, parts, move
import clamp

union,cut = tm.boolean.union,tm.boolean.difference
LUGS = [(u-104,v) for u,v in b.POD_TAPS]
SEAT = -14
FACE = -16.5
D = 8.2 + 1.3 + 16.45 - 9
RIM = FACE-17


def wall(w,v0,v1,d0,d1,x=0):
    return b.box([w,v1-v0,d1-d0],[x,(v0+v1)/2,(d0+d1)/2])


def axial(d,v0,v1,x,z):
    return move(p.turn(p.cyl(d,v0,v1),0,-90),x,0,z)


def world(m):
    return p.pod(move(m,0,-42,0))


def board():
    return union([wall(28,28,56,6.6,8.2),wall(14,7.9,28.1,6.6,8.2),
                  wall(24,-10.5,8,6.6,8.2)])


def jack(centre):
    # Flange, conservatively boxed rear body and open nose. No tail pin detail.
    return cut([union([wall(30.3,SEAT,-11.5,centre-9,centre+9),
                       wall(19.05,-12,5.92,8.2,centre+9),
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


def assembly(hood=False):
    half = 23 if hood else 19
    holes=[p.cyl(3.4,-1,6,x,y) for x,y in LUGS]
    rear=union([wall(44,7.9,72,0,3.2),wall(half*2,SEAT,8,0,3.2),
                wall(25,30,55,3,6.6)])
    rear=cut([rear,*holes])
    # The backplate and shell ears share the four original M3 tapping positions.
    ears=[wall(12,10,22,3.2,5.2,x) for x in (-15,15)]
    outer=union([wall(36,24,61,3.2,17),wall(44,60,72,3.2,5.2),
                 wall(19,7.9,25,3.2,17),*ears,wall(half*2+6,RIM,9.8,3.2,32.4)])
    inner=union([wall(29,27.5,56.8,2,13.5),wall(15,7.9,28,2,13.5),
                 wall(33,-12,8.4,2,27.2),wall(15,7,9,2,14),
                 wall(34 if hood else 32,-14.2,-11,2,26.6),wall(half*2+1,RIM-1,SEAT+.45,2,30.2)])
    # Rear-loading C-shaped seat for a trial seal. Clip windows never
    # enter the sealed volume. The rear edge is open below the floor.
    slots=[]
    for sign in [-1,1]:
        for z in [10,20]:
            slots.append(wall(6,-31,-16.3,z-.6,z+.6,sign*(half+1)))
        slots.append(wall(6,-16.5,-15.9,9.4,20.6,sign*(half+1)))
    shell=cut([outer,inner,*holes,*slots])
    for s in [-1,1]:
        # Rib immediately below floor, with finger purchase on the outside.
        shell=union([shell,wall(2.35,-19.5,-16.5,11,19,s*(half-.25)),
                     wall(1.5,-22,-18,11,19,s*(half+3.5))])
    label=warning()
    # Prove that the full lettering has 1.8 mm of solid backing in the skirt.
    lo,hi=label.bounds
    assert FACE-hi[1]>1.8 and lo[1]-RIM>1.8 and half-hi[0]>2
    backing=wall(33,lo[1],hi[1],30.2,31.999)
    shell=cut([shell,label])
    b.filled(shell,backing,"skirt warning wall")
    assert shell.is_volume and shell.body_count==1
    cap=cut([wall(half*2,FACE,SEAT,3.2,29.7),
             wall(16.55,FACE-1,SEAT+1,D-7.275,D+7.275),
             *[axial(3.2,FACE-1,SEAT+1,s*12,D-s*4.5) for s in [-1,1]]])
    # Indicative gasket section only, excluding the joint across the rear lid.
    seal=cut([wall(half*2-.8,SEAT,SEAT+.45,3.2,29.3),
              wall(34.6 if hood else 32.6,SEAT-.1,SEAT+1,2,26.95)])
    result={'Back':rear,'Shell':shell,'Floor':cap,'Seal':seal,'PCB':board(),'Jack':jack(D)}
    for name,m,_ in p.sensor_board():
        if name.startswith(('ADXL355','LIS2DW12')):
            result[name]=move(m,0,42,0)
    for i,(x,y) in enumerate(LUGS):
        result['M3_'+str(i)]=move(p.socket_cap(3,10),x,y,5.2)
    return result


def screen(items):
    from itertools import combinations
    for (n,m),(q,v) in combinations(items.items(),2):
        if n.startswith(('ADXL','LIS')) and q.startswith(('ADXL','LIS')):continue
        b.clear(m,v,n+' vs '+q)
    for n,m in items.items():
        for x,y in LUGS:
            b.clear(m,p.cyl(10,8.21,85,x,y),'driver vs '+n)
    fixed={n:world(m) for n,m in items.items()}
    def gauge(m,label):
        for n,ref in fixed.items():
            b.clear(ref,m,label+' vs '+n)
    gauge(b.end_axis(p.cyl(6.5,-81,219),-82,c.LOCK_Z),'keeper sweep')
    for u,v in b.BRIDGE_HOLES:
        if u!=104:gauge(clamp.along_x(p.cyl(18,p.PLATE,p.PLATE+8),u-104,v-10.4),'anchor')
    for s in [-1,1]:
        for dx in (0,-clamp.RELEASE):
            gauge(move(clamp.strip(s*37),dx,0,0),'strip')
            for y in clamp.CENTRES:
                gauge(move(clamp.nut(s*37,y),dx,0,0),'nut')
    print('Fit, keeper, anchors, clamps and drivers clear',flush=True)



def lower_tool(s,stop):
    # Same solid Ø32 head, 4 × 14 × 120 handle as clamp.tool.
    # Rotate from vertically down to the outside, around each driven stud.
    y,z=s*37,clamp.CENTRES[0]
    x=clamp.FRONT-5.5
    head=clamp.along_x(p.cyl(32,x-2,x+2),y,z)
    handle=b.box([4,14,120],[x,y,z-60])
    sweep=[handle.copy().apply_transform(tm.transformations.rotation_matrix(
        np.deg2rad(s*a),[1,0,0],[0,y,z])) for a in range(stop+1)]
    return union([head,tm.util.concatenate(sweep).convex_hull])


def tool_and_access(items,hood):
    case=parts('B16')['Case']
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
                exclusion=b.box([70,20,20],[-75,s*37,clamp.CENTRES[int(high)]])
                b.clear(tool,cut([studs,exclusion]),'adjacent stud')
                for other in (-1,1):
                    for z in clamp.CENTRES:
                        if other==s and z==clamp.CENTRES[int(high)]:continue
                        b.clear(tool,move(clamp.nut(other*37,z),dx,0,0),'adjacent nut')
                for name,m in items.items():
                    b.clear(tool,world(m),'spanner vs '+name)
    for dist in [0.1,.5,1,2,4,6,8,10,12,14,16,18,20,22,24,26,28]:
        sh=move(items['Shell'],0,0,dist)
        for name,m in items.items():
            if name!='Shell' and not name.startswith('M3'):
                b.clear(m,sh,'housing fit vs '+name)
    # Conventional plug release from behind, below the steel. The hood
    # is an alternative to direct finger access and needs separate threads.
    if hood:
        for s in (-1,1):
            b.clear(axial(7,-105,FACE,s*13.5,D+s*4.5),items['Shell'],'hood fastener access')
        hood_box=wall(40,FACE-86.3,FACE,D-12.5,D+12.5)
        b.clear(hood_box,items['Shell'],'hood insertion')
        b.clear(hood_box,items['Back'],'hood rear access')
        # Hardware envelope only. A real boot must not cover the cap releases.
        for s in (-1,1):
            boss=axial(6,SEAT,FACE+6,s*13.5,D+s*4.5)
            for name in ('PCB','Shell','Seal'):
                b.clear(boss,items[name],'boss vs '+name)
        # A bare 2.5 mm cap cannot provide 5 mm deep blind fixings.
        for s in (-1,1):
            assert b.overlap(axial(6,SEAT,SEAT+3,s*13.5,D+s*4.5),items['Jack'])>0
    else:
        thumb=wall(14,RIM-5,-23.4,0,D-3)
        for name in ['Back','Shell','Floor','Jack']:
            b.clear(thumb,items[name],'rear latch access '+name)
    print('Outward spanner, front-loading shell and access gauges passed',flush=True)


def lift():
    # Sweeping the fixed envelope down is equivalent to lifting the case.
    case=parts('B16')['Case']
    for dx in [-clamp.TAKEUP,0]:
        for probe in (wall(45,-130,72,0,17),wall(55,-180,9.8,0,32.4)):
            b.clear(move(case,dx,0,0),world(probe),'lift sweep')
    print('Clipped B16 vertical lift clear')


def preview(items,hood):
    # Export only a review scene, never release meshes or viewer inputs.
    scene=tm.Scene()
    def add(name,m,colour):
        obj=m.copy().apply_scale(.001)
        obj.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(
            name=colour,baseColorFactor=list(bytes.fromhex(colour))+[255],
            metallicFactor=.05,roughnessFactor=.55))
        scene.add_geometry(obj,geom_name=name,node_name=name)
    for name,m in items.items():
        colour={'Shell':'388984','Floor':'e9dfc3','Back':'324e54','Seal':'db6842',
                'PCB':'24623a','Jack':'8497ac'}.get(name,'c7cacc' if name.startswith('M3') else '262634')
        add(name,m,colour)
    if hood:
        add('BootFlange',wall(40,FACE-8,FACE,D-12.5,D+12.5),'39445c')
        add('Boot',axial(25,FACE-86.3,FACE-8,0,D),'33394c')
        for s in [-1,1]:
            add('UnverifiedBoss'+str(s),axial(6,SEAT,FACE+6,s*13.5,D+s*4.5),'ef7737')
    else:
        add('PlugGauge',wall(11.8,-44,-17,D-4,D+4),'768891')
        add('CableGauge',axial(6,-92,-44,0,D),'364152')
    scene.export(HERE/('hood-study.glb' if hood else 'short-study.glb'))


if __name__=='__main__':
    lift()
    for hood in (False,True):
        items=assembly(hood)
        screen(items)
        tool_and_access(items,hood)
        preview(items,hood)
