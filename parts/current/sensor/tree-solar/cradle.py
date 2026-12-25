"""Single slide-in solar cradle. +X is outboard. Print with the fork lugs down."""
from check import b, tm, np, move, rot, p105
from scipy.optimize import brentq
import joint

# All heights in the pin frame. Keep the feet and pin line fixed.
# Keep at least 2.5 mm of solid roof between the fork crown and the
# panel channel. FIT0600 eyelets run 2.5 mm below the sheet on entry.
DROP = (15, 13.4)
STOP_HEIGHT = 3.5
STOP_INNER, STOP_OUTER = 28, 40
STOP_TAPER = .5
STOP_FACE = -94.45
# Prescribed insertion path for clearance checks and the viewer only.
# This is not a permissible flex specification for either physical panel.
BOW = 4.6
HALF = 24.75
# Thicken the continuous rails towards the open centre. Preserve the outside
# fork cheeks, the bed plane and the height of the panel seats.
SPINE_INNER = 49
SPINE_TOP = 4.5

# From the unchanged pin-head clearance tangent, flare out to full
# width just below both grooves. 1.6 mm out per mm up needs 0.16 mm
# layers here (0.256 mm sideways step). Heights are in the pin frame.
SHOULDER = [(61,-8.4), (65,-4.4), (81,5.6)]
# Only the entry end needs the pin-head relief. Carry the forward
# hooks down almost to the bed at a full 45 degrees.
FORWARD = [(61,-14.4), (81,5.6)]
FLARE = 8


def lowered(m, df=False):
    return move(m, 0, 0, -DROP[df])


def plate(points,z0,z1):
    m=b.md.CrossSection([points]).extrude(z1-z0).to_mesh()
    return move(tm.Trimesh(m.vert_properties[:,:3],m.tri_verts),0,0,z0)


def rib(points,y0,y1):
    return move(rot(plate(points,0,y1-y0),90,0),0,y1,0)


def block(x0,x1,y0,y1,z0,z1):
    return b.box([x1-x0,y1-y0,z1-z0],[(x0+x1)/2,(y0+y1)/2,(z0+z1)/2])


def panel(df):
    return {k: lowered(m, df) for k, m in reference_panel(df).items()}


def reference_panel(df):
    """Panel in the original rail coordinates for local lip sections."""
    if not df:
        return {'PV':p105.rim(),'Junction':p105.junction()}
    result={'Sheet':block(-93,187,-75,75,22.5,24.5),
            'Outlet':block(136,216,-21,21,24.5,39.5)}
    for x in (-85.5,179.5):
        for y in (-67.5,67.5):
            result[f'Eye{x}_{y}']=b.cylinder(12,20,27,x,y)
    return result


def rail_profile(df):
    """One YZ section. Dimensions refer to the seated panel, not the bed."""
    wall, lip = (75.55,69.8) if df else (74.95,68.7)
    lower, upper, roof = (19.55,25.94,33.4) if df else (22,25.75,34.4)
    # Circular arc, tangent at 45° at the wall and 16° at the tip.
    # Fine layers at the return keep lateral growth below 0.28 mm.
    angles = np.radians(np.linspace(45,16,49))
    radius = (wall-lip)/(np.sin(angles[0])-np.sin(angles[-1]))
    run = radius*(np.sin(angles[0])-np.sin(angles))
    rise = radius*(np.cos(angles)-np.cos(angles[0]))
    if df:
        # The taller entrance stops require more bow. Relieve only the
        # first 3 mm of the eyelet-side roof by up to 0.3 mm; smoothly
        # return to the original arc before the retaining tip. This clears
        # the tilted eyelet at the full 0.5 mm lateral travel allowance.
        t = np.minimum(run/3,1)
        rise += .3*(1-3*t*t+2*t*t*t)
    assert np.max(.08*np.diff(run)/np.diff(rise)) < .28
    assert roof-upper-rise[-1] >= 4
    points = [(81,roof),(lip,roof)]
    points.extend(zip(wall-run[::-1],upper+rise[::-1]))
    if df:
        # The raised seat carries the sheet outside both rows of eyelets.
        points.extend([(wall,22.5),(74.3,22.5),(74.3,lower)])
    else:
        points.append((wall,lower))
    return points


def rail_sample(df):
    return lowered(reference_sample(df), df)


def reference_sample(df, previous=False):
    # A short, paired section kept at working width by a thin bottom tie.
    # Remove a whole number of layers below the grooves for a faster print.
    # Use the actual outer slope and wall rather than the centre fork.
    shoulder = SHOULDER if previous else FORWARD
    points = [(SPINE_INNER,-5),(61,-5)] + [(y,z+DROP[df]) for y,z in shoulder]
    points += rail_profile(df)
    if previous:
        points += [(54,19.55 if df else 22),(54,SPINE_TOP+DROP[df]),
                   (SPINE_INNER,SPINE_TOP+DROP[df])]
    else:
        points.append((SPINE_INNER,19.55 if df else 22))
    ends = [tm.boolean.intersection([transverse(points,0,24,side),block(-1,25,-85,85,13,40)])
            for side in (-1,1)]
    return tm.boolean.union([*ends,block(7,17,-52,52,13,15.4)])


# Between the lugs, the central finger has a 16 mm width with R5
# shoulders. Its 45 degree tangent has |x|+z = 3-5+5*sqrt(2).
# Offset the two slopes by 0.27 mm normal to that tangent. The 3.7 mm
# crown closes above the finger, without moving the pin or panel seat.
LUG_GAP = 16.5
CROWN = 3.7
RISE = 3.6


def fork_relief(side):
    half, top = LUG_GAP/2, CROWN/2
    start = RISE - (half-top)
    assert .25 < (RISE+top-(3-5+5*np.sqrt(2)))/np.sqrt(2) < .3
    profile = [(-half,-18),(half,-18),(half,start),
               (top,RISE),(-top,RISE),(-half,start)]
    return rib(profile,*sorted([61*side,80*side]))


def windows(df):
    # Preserve continuous material over the fork group and both end stops.
    # Keep an extra saddle above the forward tie for the longer panel.
    return [(-72, -HALF), (HALF, 73), (96, 147)] if df else [(-72, -HALF), (HALF, 102)]


def saddles(df):
    ends = [-104] + [x for pair in windows(df) for x in pair] + [188 if df else 130.5]
    return list(zip(ends[::2], ends[1::2]))


def transverse(poly, x0, x1, side):
    m = plate(poly, x0, x1)
    return m.apply_transform(np.array([[0,0,1,0], [side,0,0,0], [0,1,0,0], [0,0,0,1]]))


def crown(df, roof):
    # Roll the exposed corners around a 5 mm ball. Use a smaller radius
    # along the inside to keep material above the curved panel return.
    # The rectangular base retains the full width of every saddle.
    base = roof-8
    masks = [block(-105,193,-82,82,-18,base)]
    angles = np.linspace(0,np.pi/2,13)
    for lo,hi in saddles(df):
        points = []
        for x,dx in ((lo,1),(hi,-1)):
            for sy in (-1,1):
                points.append((x,sy*81,base))
                for a in angles:
                    points.append((x+dx*2*(1-np.cos(a)),sy*70,roof-2*(1-np.sin(a))))
                    r = 5*np.cos(a)
                    points.extend((x+dx*(5-r*np.cos(t)),sy*(76+r*np.sin(t)),roof-5+5*np.sin(a))
                                  for t in angles)
        mesh = b.md.Manifold.hull_points(np.array(points)).to_mesh()
        masks.append(tm.Trimesh(mesh.vert_properties[:,:3],mesh.tri_verts))
    return tm.boolean.union(masks)


def seat_roots(df, side):
    """Full-width seats with tangent runouts into the long rail."""
    floor = channel_floor(df)
    t = np.linspace(0,1,25)
    transition = list(zip(FLARE*t, floor-(floor-SPINE_TOP)*t*t*(3-2*t)))
    arc = np.linspace(0,np.pi/2,25)
    for start,stop in windows(df):
        # Roll down along the spine on either side of the opening.
        for x,sign in ((start,1),(stop,-1)):
            cap = [(x,-17),(x+sign*FLARE,-17)]
            cap += [(x+sign*dx,z) for dx,z in reversed(transition)]
            # Reverse the reflected polygons to keep positive winding.
            yield rib(cap[::sign],*sorted([side*SPINE_INNER,side*61]))
            if abs(x)==HALF:
                continue  # Straight sides beside the three moving fingers.
            # Fan the outer buttress lengthwise into the rail. Clip it to
            # the same ramp so each layer rests on the layer below it.
            shoulder = SHOULDER if x<0 else FORWARD
            curve = [(x+sign*FLARE*(1-np.cos(a)),side*(61+FLARE*(1-np.sin(a))))
                     for a in arc]
            outline = [(x,side*61),*curve]
            fan = plate(outline[::-sign*side],-17,floor)
            wedge = transverse([*shoulder,(81,floor),(61,floor)],
                               *sorted([x,x+sign*FLARE]),side)
            top = rib(cap[::sign], *sorted([side*61,side*(61+FLARE)]))
            yield tm.boolean.intersection([fan,wedge,top])


def bow_section(width,thick,seat,bow):
    radius = brentq(lambda r:(r-thick/2)*(1-np.cos(width/r))-bow,100,10000)
    def section(y,t):
        return ((radius+t-thick/2)*np.sin(y/radius),
                seat+bow+t-(radius+t-thick/2)*(1-np.cos(y/radius)))
    return radius,section


def channel_floor(df):
    return (19.55 if df else 22)-DROP[df]


def entrance_stops(df):
    seat = 9.1 if df else 7
    top = seat+STOP_HEIGHT
    # Each stop runs to the rear edge of the tie. Keep both edge breaks
    # symmetric so the panel must be bowed in either direction.
    profile = [(-104,0),(STOP_FACE,0),(STOP_FACE,top-.2),
               (STOP_FACE-.2,top),(-103.8,top),(-104,top-.2)]
    # Blend straight onto the channel floor, below the eyelet sweep.
    floor = channel_floor(df)
    inner,outer = STOP_INNER, STOP_OUTER
    radius = 3 if df else 1.5
    curve = [(outer+radius*(1-np.sin(t)),floor+radius*(1-np.cos(t)))
             for t in np.linspace(0,np.pi/2,13)]
    stops = []
    for sign in (-1,1):
        stop = rib(profile,*sorted((inner*sign,outer*sign)))
        # Tilt the complete head so both 0.2 mm bevels follow the
        # bowed sheet. A horizontal bevel cut short leaves a triangular
        # ridge. The sheared lower edge stays buried in the shelf.
        slope = STOP_TAPER/(outer-inner)
        shear = np.eye(4)
        shear[2,1] = -sign*slope
        shear[2,3] = inner*slope
        stop.apply_transform(shear)
        # The full 12 mm depth of the tie carries the shelf into the rail.
        # Only the retaining face and its fillet project above the shelf.
        web = block(-104,-92,*sorted((inner*sign,55*sign)),-17,floor)
        shoulder = transverse([(outer-1,floor-1),(outer+4,floor-1),(outer+4,floor),
                               *curve,(outer-1,floor+radius)],-104,STOP_FACE,sign)
        stops.append(tm.boolean.union([stop,web,shoulder]))
    return stops


def cradle(df):
    end = 188 if df else 130.5
    roof = (33.4 if df else 34.4)-DROP[df]
    floor = channel_floor(df)
    assert floor - RISE >= 2.5
    # The rear crossbar is continuous under the paired entrance stops.
    members = [block(-104,-92,-60,60,-17,-9), block(75,87,-60,60,-17,-9)]
    cuts = []
    # Reuse the channel including the arc, the guide wall and the eyelet step.
    lip = [(y,z-DROP[df]) for y,z in rail_profile(df)]
    for side in (-1,1):
        def span(a,b):
            return sorted([a*side,b*side])
        # Central bearing stays on the same three fingers. The outer bevel
        # starts above the middle arch to clear the elbow on the 45 degree fork.
        # Both spans continue past the central lugs, with no step at
        # the high-moment forward junction or at the cross ties.
        members.append(block(-104,end+4,*span(SPINE_INNER,61),-17,SPINE_TOP))
        # Carry every seat onto the spine at the same inner edge. The
        # old outer bevel left a notch along the top of the spine.
        seat = [*lip,(SPINE_INNER,floor)]
        central = [(SPINE_INNER,-17),(61,-17),(61,3.6),(79,3.6),(81,5.6),*seat]
        members.append(transverse(central,-HALF,HALF,side))
        for t in (-1,1):
            x = 16.5*t
            members.append(block(x-8.25,x+8.25,*span(60,79.5),-17,floor))
        members.append(block(-10,10,*span(60,79),-3,floor))
        cuts.extend([fork_relief(side),joint.bore(side)])
        # Keep the lower 45 degree ramp clear of the pin head. Spread
        # the load into the rail above it with a wider shoulder.
        members.extend(seat_roots(df,side))
        # Keep both fork paths and the pin release clear. Only the outlying
        # saddles flare out below the top of the fingers.
        for lo,hi in [(-104,-72), (73,96), (147,end+4)] if df else [(-104,-72),(102,end+4)]:
            ramp = SHOULDER if lo<0 else FORWARD
            outer = [(SPINE_INNER,-17),(61,-17),*ramp,*seat]
            members.append(transverse(outer,lo,hi,side))

        edge = 61 if df else 63  # inner edge of the downhill stop only
        members.append(transverse([(edge,5.8),(75.2,5.8),(81,11.6),(81,17),(edge,17)],
                                  end,end+4,side))
    if df:
        cuts.append(rib([(170,-18),(200,-18),(200,12)],-90,90))
    # Reduce the mid spans of the cross ties, preserve all corner connections.
    for x in [-98,81]:
        for s in [-1,1]:
            centre = [(10,-9), (16,-11.6)] if x<0 else [(0,-11.6)]
            # Stop at the *inside* of the spine. Extending to the channel
            # edge cuts a slot through the rail directly under each seat.
            poly = centre+[(SPINE_INNER-8,-11.6), (SPINE_INNER,-9),
                           (SPINE_INNER,0), (centre[0][0],0)]
            cuts.append(transverse(poly, x-7, x+7, s))
    frame = tm.boolean.difference([tm.boolean.union(members), *cuts])
    frame = tm.boolean.intersection([frame,crown(df,roof)])
    return tm.boolean.union([frame, *entrance_stops(df)])
