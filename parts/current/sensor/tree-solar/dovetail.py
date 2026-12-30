"""Opposite-entry stopped dovetails. Coordinates are the positive-Y case side."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'keyed'))
from check import b, tm, np, move, rot
HERE=Path(__file__).resolve().parent
CENTRES=(-44,46.3)
ENGAGEMENT=14
TAPER=.04
# Hand-fit trial after an ASA upright required hammering and split a case.
# Relieve only the male bearing faces; existing case sockets are unchanged.
FIT_CLEARANCE=.25
BACK_RELIEF=.15
Z=42
HEAD=13
NECK=9.5
TRAVEL=14.5
BOTTOM=28.72

def side_plane(z):
    # drawn_wall() hulls the bed bevel at Z1.2 to the start of the top
    # 0.02 mm extrusion at Z69.78. Match that actual plane, not the nominal
    # draft through Z69.8: the latter left hairline steps at the socket joins.
    slope=np.tan(np.radians(.75))*(69.8-1.2)/(69.78-1.2)
    return 54-(69.78-z)*slope

def yz(profile,x0,x1):
    raw=b.md.CrossSection([profile]).extrude(x1-x0).to_mesh()
    return tm.Trimesh(raw.vert_properties[:,:3],raw.tri_verts).apply_transform(
        [[0,0,1,x0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])

def tapered(x0,x1,cut=False):
    # Back face is the broad flat facing into the socket, not the X stop.
    y0,y1,y2,y3=(81.8,84.9,88.4,90) if cut else (82+BACK_RELIEF,84.8,88.3,99)
    h,n=HEAD+TAPER*x0,NECK+TAPER*x0
    profile=[(y0,Z-h),(y1,Z-h),(y2,Z-n),(y3,Z-n),
             (y3,Z+n),(y2,Z+n),(y1,Z+h),(y0,Z+h)]
    if not cut:
        g=FIT_CLEARANCE
        # Keep the relief through the entire socket (outer face Y88.5).
        # Blend back outside it, preserving the solid leg at Y92..99.
        profile=[(y0,Z-h+g),(y1,Z-h+g),(y2,Z-n+g),(90,Z-n+g),
                 (92,Z-n),(y3,Z-n),(y3,Z+n),(92,Z+n),
                 (90,Z+n-g),(y2,Z+n-g),(y1,Z+h-g),(y0,Z+h-g)]
    m=yz(profile,x0,x1)
    m.vertices[:,2]+=TAPER*(m.vertices[:,0]-x0)*np.sign(m.vertices[:,2]-Z)
    return m

def blank(x1=7.2):
    # One flat cap and one 45-degree underside, shared with the side cheek.
    # Avoid the stacked curved heels and tiny transitions of the old socket.
    return yz([(76.1,9.3),(88.5,21.7),(88.5,62),(76.1,62)],-10.5,x1)

def socket_bodies():
    # Clip the widened pair to the same drafted planes as the case sides.
    # The closed stop remains at least 2 mm thick at the working dovetail.
    bodies=tm.boolean.union([move(blank(8 if x>0 else 7.2),x,0,0) for x in CENTRES])
    wedge=tm.convex.convex_hull(np.array([[sign*side_plane(z),y,z]
        for z in (0,64) for y in (60,100) for sign in (-1,1)]))
    return tm.boolean.intersection([bodies,wedge])

def cavity():return tapered(-7.2,12,True)
def socket():return tm.boolean.difference([blank(),cavity()])
def tail():return tapered(-7,7)

def feet():
    return tm.boolean.union([move(tail(),x,0,0) for x in CENTRES])

def corner_bridge():
    # Continue the case side planes into each socket, without a wider
    # pedestal. The inner edge follows that socket's actual body footprint.
    pieces=[]
    for centre in CENTRES:
        sign=1 if centre>0 else -1
        inner_x=centre-10.5 if sign>0 else -(centre+7.2)
        raw=yz([(67,1.2),(68,1.2),(81.6,14.8),(81.6,62),(67,62)],inner_x,54)
        wedge=tm.convex.convex_hull(np.array([[x,y,z] for z in (0,64)
            for y in (60,90) for x in (inner_x,side_plane(z))]))
        raw=tm.boolean.intersection([raw,wedge])
        # Clear the actual rounded PCB space, not a rectangular approximation.
        # The rectangle left a triangular vertical void behind the old corner.
        points=[]
        for z in (0,70):
            radius=7-(69.8-z)*np.tan(np.radians(.75))
            for sx,sy,start in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
                for angle in np.linspace(start,start+90,33):
                    t=np.radians(angle)
                    points.append([sx*44+radius*np.cos(t),sy*68+radius*np.sin(t),z])
        inner=tm.convex.convex_hull(np.array(points))
        raw=tm.boolean.difference([raw,inner])
        if sign<0:raw.apply_transform(np.diag([-1,1,1,1]))
        pieces.append(raw)
    return tm.boolean.union(pieces)

def export():
    for name,m in [('socket-body',socket_bodies()),('socket-cut',cavity()),('socket-cheeks',corner_bridge())]:
        assert m.is_volume and m.body_count==(1 if name=='socket-cut' else 2)
        m.export(HERE/(name+'.stl'))
    f,m=socket(),tail()
    for dx in np.linspace(0,TRAVEL,45):b.clear(f,move(m,dx,0,0),'dovetail entry')
    for shift in [(0,0,.3),(0,0,-.3),(0,.4,0),(-.3,0,0)]:
        assert b.overlap(f,move(m,*shift))>.01,shift

if __name__=='__main__':export()
