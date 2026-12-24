"""Drop-in panel joint. Millimetres in panel coordinates, X along the pins."""
from limbs import CS, web, window_trim
from check import tm, np, b, rot, move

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
    # Keep 2.8 mm per arm through the forward lug (ends at X24.75).
    # Ease back to the original 2.8 mm gap before the release barbs.
    t = np.linspace(0,1,25)
    wall = [(15,1.1), *zip(25+9*t, 1.1+.3*t*t*(3-2*t)), (45,1.4)]
    nose = [(15+1.1*np.cos(a),1.1*np.sin(a))
            for a in np.linspace(np.pi/2,3*np.pi/2,33)[1:-1]]
    profile = CS([[*[(x,-y) for x,y in wall],*wall[::-1],*nose]])
    slot = profile.extrude(12).translate((0,0,-6)).to_mesh()
    cut = tm.Trimesh(slot.vert_properties[:,:3],slot.tri_verts)
    return tm.boolean.difference([tm.boolean.union([body,head,*ears]),cut])


def finger_profile(angle,direction,side,lo=-DEPTH,hi=0):
    # In the vertical section, the first two edges follow the lug.
    # For the low 45° fork, turn level just outside the rail instead
    # of following the panel slope down through the antenna window.
    theta = np.radians(angle if direction else 0)*side
    c,s = np.cos(theta),np.sin(theta)
    def point(q,z):
        return (q*c+z*s,-q*s+z*c)
    inner=[point(61.5,z) for z in (hi,lo)]
    if theta < 0 or (direction and angle==45):
        cap=[point(79,z) for z in (hi,lo)]
        return inner+cap+[(99,z) for _,z in cap]
    return inner+[(99,(z-99*s)/c) for z in (hi,lo)]


def holder(foot,angle,direction,side,pose):
    prof = finger_profile(angle,direction,side)
    def finger(x0,x1):
        # Round the four long edges in the pin section. Keep straight
        # cheeks against the lugs and the full shoulder under both catches.
        radius=min(5,(x1-x0)/2-.5)
        rows=[]
        for t in np.linspace(0,np.pi/2,13):
            inset=radius*(1-np.cos(t))
            trim=radius*(1-np.sin(t))
            profile=finger_profile(angle,direction,side,-DEPTH+trim,-trim)
            for x in (x0+inset,x1-inset):
                rows.append([(x,y*side,z) for y,z in profile])
        points=np.array(rows)
        if direction and side==1 and angle==45:
            # A concave bend. Overlap the two sweeps inside the elbow.
            bearing=tm.convex.convex_hull(points[:,:4].reshape(-1,3))
            tail=points[:,2:].copy()
            tail[:,:2,1]-=.1
            raw=tm.boolean.union([bearing,tm.convex.convex_hull(tail.reshape(-1,3))])
        else:
            raw=tm.convex.convex_hull(points.reshape(-1,3))
        return move(raw,0,0,pose[2,3]) if direction else raw.apply_transform(pose)
    members = [rot(foot,90*(1-side)),web(side,angle,direction,pose,prof)]
    for low,high in [(-END,-25),(-8,8),(25,END)]:
        pad = finger(low,high)
        if direction and side==1:
            # Trim the downhill overhang at the antenna window. The pin
            # and the full lug bearing are further inboard and above it.
            pad = tm.boolean.difference([pad,b.box([100,300,100],[0,0,36])])
        members.append(pad)
    solid = tm.boolean.union(members)
    return tm.boolean.difference([solid,window_trim(side),bore(side,angle if direction else 0).apply_transform(pose)])
