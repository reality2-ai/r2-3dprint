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
    data=shape.simplify(.012).extrude(depth).to_mesh()
    return move(rot(tm.Trimesh(data.vert_properties[:,:3],data.tri_verts),90,0),0,99,0)


def curve(points):
    t=np.linspace(0,1,49)
    u=1-t
    return list(np.stack([u**3,3*t*u*u,3*u*t*t,t**3],axis=1)@points)

def shoulders():
    outer=curve([(43,49),(43,63),(46,66),(46,76)])
    outer+=curve([(46,76),(46,86),(36,89),(36,96)])[1:]
    shoulder=CS([[(34,49),*outer,(34,96)]])
    inner=curve([(-43,76),(-43,87),(-36,90),(-36,96)])
    shoulder+=CS([[(-34,76),(-34,96),*inner[::-1]]])
    wing=curve([(-51.85,80),(-51.85,88),(-36,89),(-36,96)])
    anchor=CS([[(-51.85,76),(-34,76),(-34,96),*wing[::-1]]])
    return shoulder,anchor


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
        wide = tm.boolean.difference([wide,move(cut,x+5.06,0,0)])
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


def roots(foot):
    # Replace the old square ledges above both slides with the curved
    # shoulders. Blend the slide roots independently of the catches.
    foot=tm.boolean.difference([foot,*[b.box([30,40,20],[55*s,94,86]) for s in (-1,1)]])
    shoulder,anchor=shoulders()
    haunch=curve([(-33,43),(-33,70),(-21,64),(-19,77)])
    # Span the old lid-spring relief (X -40, Z 62.5..74.5) at full
    # post depth. The outboard catch and its free slot are beyond X -43.
    inside=CS([[(-41,43),*haunch,(-41,77)]])
    return tm.boolean.union([foot,face(shoulder,10),face(anchor,3.4),flat_seat(inside),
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
        if span>136 and direction:
            # Round bud between the main branches.
            mid = (x+crown[0])*.55
            tip = (mid,z*.53+crown[1]*.47-22)
            root+=branch([(crown[0]*.80,86+.66*span),
                          (crown[0]*.88,tip[1]-19),(mid,tip[1]-19),tip],3.6,2.6)
            root+=CS.circle(4.4,32).translate(tip)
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
    root=root.offset(2.1).offset(-2.1).simplify(.015)
    root-=CS.square([34,10]).translate((-17,76))
    # Blend the perimeter where the ribs grow from the shoulders. Restrict
    # the blend to the outside, well clear of the antenna and socket lands.
    shoulder,_=shoulders()
    # The USB foot is turned through 180 degrees, including its catch.
    if side<0:
        shoulder=shoulder.mirror((1,0))
    rim=root+shoulder
    smooth=rim.offset(4).offset(-4)
    for s in (-1,1):
        band=CS.square([26,23]).translate((26 if s>0 else -52,79))
        root+=(smooth ^ band)
    data=root.extrude(10).to_mesh()
    raw=tm.Trimesh(data.vert_properties[:,:3],data.tri_verts)
    raw=move(rot(raw,90,0),0,94*side+5,0)
    # Trim along the bearing plane. Do not extend above the frame.
    if direction and side==1 and angle==45:
        return raw
    cap=b.box([400,400,400],[0,0,-200.1]).apply_transform(pose)
    return tm.boolean.intersection([raw,cap])


def reinforced_root(foot):
    """Spread bending into both solid posts without bridging either spring slot."""
    # Draw once in the antenna side print face. The opposite side rotates
    # the entire foot including these haunches. Preserve the Y=99 print bed.
    outside = curve([(42,34),(42,41),(46,42),(46,53)])
    outside += curve([(46,53),(46,64),(46,71),(46,76)])[1:]
    inside = curve([(-34,34),(-34,42),(-28,42),(-28,54)])
    inside += curve([(-28,54),(-28,63),(-24,66),(-24,72)])[1:]
    pads = CS([[(38,34),*outside,(38,76)]])
    pads += CS([[(-39,34),*inside,(-24,76),(-39,76)]])
    return tm.boolean.union([foot,flat_seat(pads)])
