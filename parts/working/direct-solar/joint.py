"""Drop-in panel joint. Millimetres in panel coordinates, X along the pins."""
from check import tm, np, b, rot, move, p105

PITCH = 70.5
Z_PIN = -8.5
END = 37
DEPTH = 17


def prism(x0, x1, yz):
    """Sweep a convex section along the long axis."""
    return tm.convex.convex_hull(np.array([[x,y,z] for x in (x0,x1) for y,z in yz]))


def octagon(y,z,flat):
    return [(s*u,t*v) for s in (-1,1) for t in (-1,1)
            for u,v in [(y-flat,z),(y,z-flat)]]


def bore(s, tilt=0):
    section = octagon(4.15,3.85,1.6)
    if tilt in (15,25):
        # An oblique ceiling advances up to 0.75 mm per 0.20 mm layer.
        # Retain the bearing corners and bridge between two 45 degree ramps.
        a = np.radians(tilt)
        c,t = np.cos(a),np.sin(a)
        axes = np.array([[-t,-s*c],[c,-s*t]])  # world height, print height
        u,h = (np.array(section) @ axes).T
        top = max(h)
        ends = [top-max(h-u),max(h+u)-top]
        assert 0 < ends[1]-ends[0] < 4.1
        section.extend(np.array([[w,top] for w in ends]) @ axes.T)
    return move(prism(-45,45,section),0,s*PITCH,Z_PIN)


def pin():
    # The two spring fingers squeeze across Y, parallel to the print bed.
    # Full solid shear section between the end handle and the split root.
    body = prism(-END-.4, END+6, octagon(3.9,3.6,1.6))
    head = prism(-END-5,-END-.3,octagon(7,3.6,1.6))
    ears = []
    for s in (-1,1):
        profile = [(END+.35,3),(END+.35,5.05),(END+2,5.05),(END+6,3.4),(END+6,3)]
        # Support the catches with a 45 degree lead-in from the lower bevel.
        points = [[x,s*y,z] for x,y in profile for z in (-.85, .85)]
        points += [[x,s*y,z] for x in (END+.35,END+2) for y in (3,3.9) for z in (-2,2)]
        ears.append(tm.convex.convex_hull(np.array(points)))
    slot = b.box([36,2.8,12],[33,0,0])
    return tm.boolean.difference([tm.boolean.union([body,head,*ears]),slot,b.cylinder(2.8,-6,6,15,0)])


def frame():
    # Copy the rail bearing profile and latch centres from the current ring.
    ring = p105.rounded(168,174,3,0,14)
    cuts = [p105.rounded(142,120,13,-1,16)]
    ears = []
    for s in (-1,1):
        cuts.append(b.box([172,8,6],[0,84*s,2]))
        cuts.append(prism(-86,86,[(80*s,4),(84*s,4),(84*s,5),(80*s,9)]))
        cuts.append(b.box([6.7,3.2,6],[18+s*24,86.4*s,12.1]))
        for t in (-1,1):
            ears.append(move(prism(-8.25,8.25,octagon(9,9,2)),16.5*t,PITCH*s,-8))
        cuts.append(bore(s))
    return tm.boolean.difference([tm.boolean.union([ring,*ears]),*cuts])


def finger_profile(angle,direction,side):
    # Coordinates in a vertical section, outward distance from centre and
    # height relative to the frame centre. The outside face is the print bed.
    theta = np.radians(angle if direction else 0)*side
    c, s = np.cos(theta),np.sin(theta)
    def point(q,z):
        return (q*c+z*s, -q*s+z*c)
    inner = [point(61.5,z) for z in (0,-DEPTH)]
    if theta < 0:
        # Cap the tall end level once past the bearing, below the rail.
        cap = [point(79,z) for z in (0,-DEPTH)]
        return inner+cap+[(99,z) for _,z in cap]
    return inner+[(99,(z-99*s)/c) for z in (0,-DEPTH)]


def holder(foot,angle,direction,side,pose):
    # Three bearing fingers printed out from the same plane as the feet.
    prof = finger_profile(angle,direction,side)
    h = pose[2,3]
    def finger(x0,x1):
        raw = prism(x0,x1,[(y*side,z) for y,z in prof])
        return move(raw,0,0,h) if direction else raw.apply_transform(pose)
    members = [rot(foot,90*(1-side)),b.box([86,10,10],[0,94*side,91])]
    for low,high in [(-END,-25),(-8,8),(25,END)]:
        pad = finger(low,high)
        members.append(pad)
        # Tie back only in the outermost 10 mm. Keep the antenna slot open.
        heel = tm.boolean.intersection([pad,b.box([250,10,400],[0,94*side,200])])
        x = (low+high)/2
        starts = [x] if x else [-28,28]
        for start in starts:
            bottom = b.box([12 if x else 9,10,8],[start,94*side,91])
            members.append(tm.util.concatenate([heel,bottom]).convex_hull)
    solid = tm.boolean.union(members)
    return tm.boolean.difference([solid,bore(side,angle if direction else 0).apply_transform(pose)])
