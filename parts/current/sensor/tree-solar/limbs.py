"""Branch contours in the flat print face. The three bearing fingers stay solid."""
from check import b, tm, np, rot, move

CS = b.md.CrossSection

def branch(points,r0,r1):
    # Smooth cubic centreline with a round terminal at each end.
    t=np.linspace(0,1,49)
    v=1-t
    xy = np.stack([v**3,3*v*v*t,3*v*t*t,t**3],axis=1)@np.array(points)
    r = r0*v+r1*t
    normals = np.gradient(xy,axis=0)[:,::-1]*[-1,1]
    normals *= (r/np.maximum(.001,np.linalg.norm(normals,axis=1)))[:,None]
    outline = np.concatenate([xy-normals,(xy+normals)[::-1]])
    return (CS([outline])+CS.circle(r0,32).translate(xy[0])+CS.circle(r1,32).translate(xy[-1]))



def face(shape, depth):
    # Grow from the outside print face back towards the case.
    data=shape.simplify(.001).extrude(depth).to_mesh()
    return move(rot(tm.Trimesh(data.vert_properties[:,:3],data.tri_verts),90,0),0,99,0)


def curve(points):
    t=np.linspace(0,1,49)
    u=1-t
    return list(np.stack([u**3,3*t*u*u,3*u*t*t,t**3],axis=1)@points)

def shoulders():
    # Single boundary from each spring root into the crown. Keep the
    # antenna clip stops 32 mm apart and the 34 mm opening above them.
    left=curve([(-43,76),(-43,87),(-36,90),(-36,96)])
    right=curve([(46,76),(46,86),(36,89),(36,96)])
    ledge=curve([(16,78),(16,76.9),(16.9,76),(18,76)])
    return CS([[*right,*left[::-1],(-16,76),(-16,81),(-17,81),(-17,86),
               (17,86),(17,81),(16,81),*ledge,(21,76)]])


def flat_seat(pads):
    # Continue the plane of each slide onto the wide 45° post before
    # flaring out. Keep the full haunch above the key and on the bed side.
    # The cut retreats into the part as the print grows from Y99 to Y89.
    wide = face(pads,10)
    relief = CS([[(0,88),(8,88),(8,91),(5,91),
                  *curve([(5,91),(2,91),(1,89.6),(0,89.6)])[1:]]])
    raw = relief.extrude(24).to_mesh()
    cut = tm.Trimesh(raw.vert_properties[:,:3],raw.tri_verts)
    # Taper out the relief above Z51 instead of cutting a ledge.
    ramp = face(CS([[(0,30),(8,30),(8,59),(0,51)]]),12)
    cut = tm.boolean.intersection([move(cut,0,0,33),ramp])
    for x in (-38,38):
        wide = tm.boolean.difference([wide,move(cut,x+5.07,0,0)])
    return wide


def slide_fillet(x):
    # Ease the upper re-entrant corner where the key meets the post.
    # The socket ends at Y88.5, Z51. Retain 0.14 mm there and the
    # full square retaining land farther in. Print from large Y to small.
    radius = .65
    arc = [(89-radius+radius*np.sin(a),50.84+radius*(1-np.cos(a)))
           for a in np.linspace(0,np.pi/2,17)]
    section = CS([[(88.35,50.5),(89.15,50.5),(89.15,51.49),*arc[::-1]]])
    raw = section.extrude(7.82).to_mesh()
    part = tm.Trimesh(raw.vert_properties[:,:3],raw.tri_verts)
    return part.apply_transform([[0,0,1,x-2.75],[1,0,0,0],[0,1,0,0],[0,0,0,1]])


def roots(foot, wide=False):
    # Reuse only the tested slide toes, keys and flexible catches. The
    # former deck had a diagonal brace ending in a spike beside the spring.
    lower = b.box([120,40,42],[0,94,21])
    keys = b.box([100,12,30],[0,83,45])
    catches = [b.box([10,30,36],[-48.25,94,58]),
               b.box([8.9,30,37],[28.3,94,58.5])]
    foot = tm.boolean.intersection([foot,tm.boolean.union([lower,keys,*catches])])
    wing=curve([(-51.85,80),(-51.85,88),(-36,89),(-36,96)])
    anchor=CS([[(-51.85,76),(-34,76),(-34,96),*wing[::-1]]])
    # A single profile per post avoids the ridge where the previous
    # 45° reinforcing pads crossed the thinner curved haunches.
    if wide:
        inside=curve([(-33.6,36),(-33.15,42),(-28,43),(-28,54)])
        inside+=curve([(-28,54),(-28,66),(-21.4,66),(-19,74)])[1:]
        outside=curve([(42.4,36),(42.88,42),(46,43),(46,53)])
    else:
        inside=curve([(-32.93,52),(-32.93,65),(-22,64),(-19,74)])
        outside=curve([(43.07,52),(43.07,62),(46,66),(46,76)])
    inside+=curve([(-19,74),(-18.55,75.5),(-18,76),(-16,76)])[1:]
    # Both posts overlap the shoulder internally above Z76. Keep the
    # spring slots open and the keys flush along their full width.
    if not wide:
        inside.insert(0,(-32.93,41))
        outside.insert(0,(43.07,41))
    left=CS([[(-43,41),*inside,(-16,77),(-42,77),(-42,76),(-43,76)]])
    right=CS([[(33,41),*outside,(46,76),(45,76),(45,77),(33,77)]])
    posts=flat_seat(left+right) if wide else face(left+right,10)
    return tm.boolean.union([foot,posts,face(anchor,3.4),
                             slide_fillet(-38),slide_fillet(38)])


def window_trim(side):
    # Give the print face a shallow arch. Fade it back to the original
    # ceiling over 5 mm so the rear half still stops both clip patterns.
    arc = np.linspace(0,np.pi,65)
    upper = CS([[(-17,83),(17,83),*zip(17*np.cos(arc),86+2.4*np.sin(arc))]])
    # Ease just the outer 0.45 mm of each 1 mm bottom ledge.
    for sign in (-1,1):
        corner = [(16.45-.45*np.cos(t),80.55+.45*np.sin(t))
                  for t in np.linspace(0,np.pi/2,13)]
        tip = CS([[(15,80.55),*corner,(16.45,82),(15,82)]])
        upper += tip if sign>0 else tip.mirror((1,0))
    # A quadratic roll limits growth to 0.19 mm per 0.2 mm printed layer.
    t = np.linspace(0,1,25)
    slope = CS([[(94,78),(100,78),(100,90),*zip(94+5*t[::-1],86+2.4*t[::-1]**2)]])
    mesh = slope.extrude(40).to_mesh()
    stop = tm.Trimesh(mesh.vert_properties[:,:3],mesh.tri_verts)
    stop.apply_transform(np.array([[0,0,1,-20],[1,0,0,0],[0,1,0,0],[0,0,0,1]]))
    return rot(tm.boolean.intersection([face(upper,5),stop]),90*(1-side))


def web(side, angle, direction, pose, prof):
    # Root plate preserves the original 34 x 5 antenna window.
    ht=pose[2,3]
    a=np.radians(0 if direction else angle)
    ca,sa=np.cos(a),np.sin(a)
    outer=[z for u,z in prof if u>98]
    def seat(x):
        return np.array([x*ca+np.mean(outer)*sa,ht-x*sa+np.mean(outer)*ca])
    crown = seat(0)
    span = crown[1]-86
    root = CS.square([60,6]).translate((-30,86))
    if span<10:
        # Low side has no room for a branching trunk. Tie all three
        # fingers together with a single continuous bearing shoulder.
        root = CS.square([74,10]).translate((-37,86))
    for s in (() if span<10 else (-1,1)):
        x,z=seat(s*31)
        h=z-86
        width=min(13,h*.16)
        # Broad roots narrow into two bowed perimeter ribs.
        root+=branch([(31*s,85),(s*(30-width),86+.27*h),
                      (x+s*width*1.18,z-.35*h),(x,z)],10,6)
        root+=branch([(31*s,86),(s*19,86+.11*span),
                      (crown[0]*.21,86+.095*span),(crown[0]*.27,86+.31*span)],8.5,7.6)
        if span>40:
            # Fork with the natural sweep of the logo, tangential to the trunk.
            target = (x+s*width*.18,z-.24*h)
            root+=branch([(crown[0]*.5,86+.42*span),
                          (crown[0]*.54,86+.60*span),
                          (x+s*width*.09,z-.46*h),target],6.1,5.7)
    if span>20:
        root+=branch([(crown[0]*.27,86+.30*span),
                      (crown[0]*.39,86+.59*span),
                      (crown[0],crown[1]-.2*span),tuple(crown)],7.8,6.7)
    # Close the tiny gaps between converging stems before rounding. These
    # leave near-tangent loops on the higher half of the sideways pair.
    if direction and side<0:
        if angle==15:
            for sign in (-1,1):
                root+=CS.circle(3,48).translate((29*sign,125.4))
        elif angle==45:
            root+=CS.circle(5.3,48).translate((0,95))
    # Merge in the print plane before rounding. Overlaying two slightly
    # different polygon approximations left fins where the outlines crossed.
    root=root.offset(2.1, quality=64).offset(-2.1).simplify(.01)
    # Clear the cusp at the two infill circles on the tall 15° fork.
    if direction and side<0 and angle==15:
        root=root.offset(-.12).offset(.12, quality=24)
    root ^= CS.square([140,250]).translate((-70,76))
    root -= CS.square([34,10]).translate((-17,76))
    shoulder=shoulders()
    if side<0:
        shoulder=shoulder.mirror((1,0))
    rim=root+shoulder
    smooth=rim.offset(4, quality=96).offset(-4).simplify(.018)
    for x in (-55,23):
        band=CS.square([32,28]).translate((x,77))
        rim=(rim-band)+(smooth ^ band)
    # Keep the mating edge exactly planar after simplifying the curved rim.
    loops=rim.simplify(.018).to_polygons()
    for loop in loops:
        loop[loop[:,1] < 76.02,1]=76
    data=CS(loops).extrude(10).to_mesh()
    raw=tm.Trimesh(data.vert_properties[:,:3],data.tri_verts)
    raw=move(rot(raw,90,0),0,94*side+5,0)
    # Trim along the bearing plane. Do not extend above the frame.
    if direction and side==1 and angle==45:
        return raw
    cap=b.box([400,400,400],[0,0,-200.1]).apply_transform(pose)
    return tm.boolean.intersection([raw,cap])
