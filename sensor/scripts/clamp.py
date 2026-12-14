"""Fit study for two removable-case pressure strips on the welded plate (mm)."""
import numpy as np
import trimesh as tm

import build as b
import compact as c

CENTRES = (15.6,44.6)
TAKEUP = .8  # Case moves away from the wall to meet the underside of the heads.
RELEASE = 1.5  # One M10 x 1.5 turn, provisional.
FRONT = -69+TAKEUP


def along_x(m,y,z):
    return m.apply_transform(tm.transformations.rotation_matrix(
        np.pi/2,[0,1,0])).apply_translation([0,y,z])


def strip(y):
    blank = b.box([3,28,54],[FRONT-1.5,y,30.1])
    holes = [along_x(b.cylinder(11,FRONT-4,FRONT+1),y,z) for z in CENTRES]
    return tm.boolean.difference([blank,*holes])


def nut(y,z):
    # Thread envelopes touch at nominal diameter. 16 mm AF x 5 thin nut.
    hexagon = tm.creation.cylinder(radius=8/np.cos(np.pi/6),height=5,sections=6)
    m = tm.boolean.difference([hexagon,b.cylinder(10,-3,3)])
    m.apply_translation([0,0,FRONT-5.5])
    return along_x(m,y,z)


def tool(side,upper):
    # Clearance envelope excluding the driven stud. A 32 mm round head and
    # 14 mm wide handle swept +/- 18 degrees from the side or from below.
    y,z = side*37,CENTRES[int(upper)]
    x = FRONT-5.5
    head = along_x(b.cylinder(32,x-2,x+2),y,z)
    corners = []
    for a in np.linspace(-18,18,19):
        t = np.deg2rad(a)
        for grip in [-7,7]:
            for length in [0,120]:
                u = length*np.cos(t)-grip*np.sin(t)
                v = length*np.sin(t)+grip*np.cos(t)
                dy,dz = (side*u,v) if upper else (v,-u)
                for dx in (-2,2):
                    corners.append([x+dx,y+dy,z+dz])
    return tm.boolean.union([head,tm.convex.convex_hull(corners)])


def check(parts, bases=c.BASES):
    studs = c.shift(b.welded_bolts(),-c.DROP)
    plate = c.shift(b.bracket_mesh(parts,'welded-plate'),-c.DROP)
    heads = c.shift(b.bridge_heads('welded-plate'),-c.DROP)
    strips = [strip(s) for s in (-37,37)]
    nuts = [nut(s,z) for s in (-37,37) for z in CENTRES]
    for strip_mesh in strips:
        for fastener in nuts:
            b.clear(strip_mesh,fastener,'nut on strip')
            if abs(strip_mesh.centroid[1]-fastener.centroid[1])<1:
                b.blocked(strip_mesh,c.advance(fastener,.05),'nut bearing')
    pin = c.advance(c.keeper_pin(),TAKEUP)
    latch = [c.advance(m,TAKEUP) for m in c.keeper_lock()]
    pin_path = c.advance(b.end_axis(b.cylinder(6.5,-81,219),-82,c.LOCK_Z),TAKEUP)
    head_path = c.advance(b.end_axis(b.cylinder(12,69,223),-82,c.LOCK_Z),TAKEUP)
    drop = b.box([3,15,32],[-82+TAKEUP,-80,14])
    for item in [pin_path,head_path,drop,pin,*latch]:
        for ob in [plate,heads,studs,*nuts,*strips]:
            b.clear(item,ob,'through pin or padlock with clamps seated')
    for dx in [0,-RELEASE]:
        for item in [*strips,*nuts]:
            b.clear(c.advance(item,dx),studs,'stud clearances')
    for s in (-1,1):
        for i,z in enumerate(CENTRES):
            tool_head = tool(s,i)
            for dx in [0,-RELEASE]:
                tool_at = c.advance(tool_head,dx)
                for item in [heads,plate,*[m for m in nuts if abs(m.centroid[1]-s*37)>1 or abs(m.centroid[2]-z)>1]]:
                    b.clear(item,tool_at,'spanner near adjacent fasteners')
                for travel in [0,TAKEUP]:
                    b.clear(c.advance(parts['base'],travel),tool_at,'spanner swing')
    for key in bases:
        case = parts[key]
        seated = c.advance(case,TAKEUP)
        for item in [studs,plate,heads,*strips,*nuts,pin,*latch]:
            b.clear(seated,item,key+' clamped fit')
        for side in (-37,37):
            for z in CENTRES:
                # Prove there is material at both faces of both retaining
                # lips. 0.2 mm interference on either side indicates contact.
                for sign in (-1,1):
                    area = b.box([20,4,12],[-66,side+8*sign,z])
                    lips = tm.boolean.intersection([seated,area])
                    b.blocked(c.advance(lips,.2),studs,'bolt head bearing')
                    b.blocked(c.advance(lips,-.2),strip(side),'strip bearing')
        print(key,'clamps seated, all eight lip contacts')
    for dz in (0,1,5,15,30,45,55,65,90):
        moving = c.shift(parts['base'],dz)
        for item in [studs,plate,heads,*[c.advance(m,-RELEASE) for m in strips+nuts]]:
            b.clear(moving,item,'case slides with clamps released')
    for dx in np.linspace(0,TAKEUP,5):
        b.clear(c.advance(parts['base'],dx),studs,'draw up to heads')
    print('Passed release, slide, take-up, tool envelope, pin travel and lock fit.')


if __name__=='__main__':
    parts = b.load(b.ROOT/'stl')
    parts.update(c.load(b.ROOT/'stl'))
    check(parts)
