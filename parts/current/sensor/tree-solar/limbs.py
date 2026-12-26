"""Branch contours in the flat print face. The three bearing fingers stay solid."""
from check import b, tm, np, rot, move
from dovetail import CENTRES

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
    # Single boundary from each solid post into the crown. Keep the
    # antenna clip stops 32 mm apart and the 34 mm opening above them.
    left=curve([(-43,76),(-43,87),(-36,90),(-36,96)])
    right=curve([(46,76),(46,86),(36,89),(36,96)])
    ledge=curve([(16,78),(16,76.9),(16.9,76),(18,76)])
    return CS([[*right,*left[::-1],(-16,76),(-16,81),(-17,81),(-17,86),
               (17,86),(17,81),(16,81),*ledge,(21,76)]])


def legs():
    # Solid posts replace the spring slots. Each broad foot carries its load
    # into the unchanged crown and brace window, within the original Y99 face.
    left_outer=curve([(-51,56),(-51,68),(-43,66),(-43,76)])
    left=CS([[(-51,32),(-37,32),(-37,56),
              *curve([(-37,56),(-37,68),(-25,76),(-16,76)])[1:],
              (-16,78),(-42,78),(-43,76),*left_outer[::-1][1:]]])
    inner,outer=CENTRES[1]-7,CENTRES[1]+7
    right_outer=curve([(outer,56),(outer,66),(46,66),(46,76)])
    right=CS([[(inner,32),(outer,32),*right_outer,(45,78),(16,78),
               (16,76),*curve([(16,76),(25,76),(inner,68),(inner,56)])[1:]]])
    return left+right

def roots(foot=None, wide=False):
    from dovetail import feet
    # The legs and upper web are blended as one outline in web().
    return feet()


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
    shoulder=shoulders()+legs()
    if side<0:
        shoulder=shoulder.mirror((1,0))
    rim=root+shoulder
    # One cubic boundary per side, from the straight post to the round
    # branch terminal. Replacing the whole edge removes the old sequence
    # of shoulder/leg bulges; both ends have a vertical tangent.
    edges=[]
    limits=(CENTRES[0]-7,CENTRES[1]+7) if side>0 else (-CENTRES[1]-7,-CENTRES[0]+7)
    for sign,start in zip((-1,1),limits):
        if direction:
            end=seat(sign*37)
        else:
            # Meet the true outer tangent of the rounded end finger.
            # The old circular branch tip left a collar beside this joint.
            x0=sign*32
            z0=min(outer)+5 if sign<0 else max(outer)-5
            end=np.array([x0*ca+z0*sa+sign*5,ht-x0*sa+z0*ca])
        dz=end[1]-56
        edge=np.array(curve([(start,56),(start,56+.42*dz),
                             (end[0],end[1]-.30*dz),tuple(end)]))
        width=np.linspace(14,12,len(edge))
        inside=edge.copy();inside[:,0]-=sign*width
        strip=np.concatenate([edge,inside[::-1]])
        rim += CS([strip if sign>0 else strip[::-1]])
        edges.append(edge)
    left,right=edges
    # Keep the bound above the tangent too: the old shoulder otherwise
    # poked back out just above the end of the new curve on the short pair.
    envelope=CS([[*left,(left[-1,0],500),(right[-1,0],500),
                  *right[::-1],(limits[1],0),(limits[0],0)][::-1]])
    rim ^= envelope
    # Small enclosed triangles at branch junctions add no useful clearance.
    # Close them before extrusion, leaving the large open arches intact.
    for loop in rim.to_polygons():
        area=.5*np.sum(loop[:,0]*np.roll(loop[:,1],-1)-loop[:,1]*np.roll(loop[:,0],-1))
        if -160 < area < 0:
            rim += CS([loop[::-1]])
    # Keep the mating edge exactly planar after simplifying the curved rim.
    loops=rim.simplify(.018).to_polygons()
    for loop in loops:
        # Full legs now share this contour; preserve their flat bottom.
        loop[loop[:,1] < 32.02,1]=32
    data=CS(loops).extrude(10).to_mesh()
    raw=tm.Trimesh(data.vert_properties[:,:3],data.tri_verts)
    raw=move(rot(raw,90,0),0,94*side+5,0)
    # Trim along the bearing plane. Do not extend above the frame.
    if direction and side==1 and angle==45:
        return raw
    cap=b.box([400,400,400],[0,0,-200.1]).apply_transform(pose)
    return tm.boolean.intersection([raw,cap])
