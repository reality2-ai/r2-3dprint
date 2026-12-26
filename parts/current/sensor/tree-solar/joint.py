"""Drop-in panel joint. Millimetres in panel coordinates, X along the pins."""
from limbs import CS, web, window_trim, face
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


def blend_back(solid,side,angle,direction,pose):
    # The rear 10 mm is the riser/finger junction, outside the cradle's
    # bearing cheeks and pin axis. Round its unified section rather than
    # overlapping rounded branch terminals with the three finger pads.
    flat=rot(solid,90,0)
    section=b.md.Manifold(b.md.Mesh(flat.vertices.astype('float32'),
                                  flat.faces.astype('uint32'))).slice(side*94).mirror((0,1))
    # A 0.02 mm overlap absorbs the float32 section/mesh rounding at the join.
    rounded=section.offset(4.52,quality=96).offset(-4.5,quality=96)
    # Ease the outer shoulders more broadly than the gaps between fingers.
    # Restrict this blend to the outer half of each end finger.
    band=CS.square([200,600]).translate((31,-300))
    band=(band+band.mirror((1,0))).rotate(0 if direction else -angle).translate((0,pose[2,3]))
    outer=section.offset(12.02,quality=128).offset(-12,quality=128)
    rounded += outer ^ band
    # Remove sub-layer hairpins where two offset arcs become tangent.
    rounded=rounded.offset(-.12).offset(.12,quality=48).simplify(.005)
    # Fill the incidental branch gaps. Deliberate windows are cut after the
    # fillets and brace relief, so smoothing cannot close them again.
    for loop in rounded.to_polygons():
        area=.5*np.sum(loop[:,0]*np.roll(loop[:,1],-1)-loop[:,1]*np.roll(loop[:,0],-1))
        if area < 0:rounded += CS([loop[::-1]])
    upper=CS.square([400,400]).translate((-200,90))
    back=face(rounded ^ upper,10.02)
    if side<0:back.apply_transform(np.diag([1,-1,1,1]))
    # Add the root fillets without trimming any finger or brace material.
    return tm.boolean.union([solid,back])


def window_sections(section):
    """Matched round-ended slots: 14 mm spine, at least 10 mm edge stock."""
    safe=section.offset(-10.05,quality=96)
    for radius in (6,5,4,3):
        seats=[]
        for sign in (-1,1):
            band=CS.square([24,300]).translate((-31 if sign<0 else 7,90))
            centres=(safe ^ band).offset(-radius,quality=96)
            candidates=[]
            for x in np.arange(14,28.01,.5)*sign:
                strip=CS.square([.001,400]).translate((x-.0005,0))
                for loop in (centres ^ strip).to_polygons():
                    lo,hi=loop[:,1].min()+.02,loop[:,1].max()-.02
                    if hi>=lo:candidates.append((hi-lo,x,(lo+hi)/2))
            if not candidates:break
            seats.append(max(candidates))
        if len(seats)!=2:continue
        # Equal widths and lengths on each riser. Short outward forks use
        # smaller slots; low sideways forks stay solid if neither pair fits.
        length=2*np.floor(min(36,*(seat[0] for seat in seats))/2)
        windows=[]
        for _,x,z in seats:
            window=CS.circle(radius,96).translate((x,z-length/2))
            window+=CS.circle(radius,96).translate((x,z+length/2))
            if length>0:window+=CS.square([2*radius,length]).translate((x-radius,z-length/2))
            assert (window-safe).area()<.001
            windows.append(window)
        return windows
    return []


def interior_windows(solid,side):
    flat=rot(solid,90,0)
    mesh=b.md.Manifold(b.md.Mesh(flat.vertices.astype('float32'),flat.faces.astype('uint32')))
    # The brace relief grows towards the outer face. Use the common stock
    # through the full web so its shallow arch keeps the same 10 mm margin.
    section=mesh.slice(side*94).mirror((0,1))
    for y in (89.01,98.99):section ^= mesh.slice(side*y).mirror((0,1))
    windows=window_sections(section)
    if not windows:return solid
    cut=face(windows[0]+windows[1],10.04)
    cut.apply_translation((0,.02,0))
    if side<0:cut.apply_transform(np.diag([1,-1,1,1]))
    return tm.boolean.difference([solid,cut])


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
    solid = blend_back(tm.boolean.union(members),side,angle,direction,pose)
    solid = tm.boolean.difference([solid,window_trim(side)])
    solid = interior_windows(solid,side)
    return tm.boolean.difference([solid,bore(side,angle if direction else 0).apply_transform(pose)])
