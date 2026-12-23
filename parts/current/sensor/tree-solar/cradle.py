"""Single slide-in solar cradle. +X is outboard. Print with the fork lugs down."""
from check import b, tm, np, move, rot, p105
import joint

# All heights in the pin frame. Keep the feet and pin line fixed.
# Keep at least 2.5 mm of solid roof between the fork crown and the
# panel channel. FIT0600 eyelets run 2.5 mm below the sheet on entry.
DROP = (15, 13.4)
POST = 1.0
ROOT = POST - 2
HALF = 24.75
# Thicken the continuous rails towards the open centre. Preserve the outside
# fork cheeks, the bed plane and the height of the panel seats.
SPINE_INNER = 49
SPINE_TOP = 4.5

# From the unchanged pin-head clearance tangent, flare out to full
# width just below both grooves. 1.6 mm out per mm up needs 0.16 mm
# layers here (0.256 mm sideways step). Heights are in the pin frame.
SHOULDER = [(61,-8.4), (65,-4.4), (81,5.6)]


def lowered(m, df=False):
    return move(m, 0, 0, -DROP[df])


def key():
    # Bring the grip down to the lowered post, keeping the barbs underneath.
    # Shift only the rounded slot root to leave a solid land below the grip.
    shaft = move(joint.pin(),-20,0,0)
    x = shaft.vertices[:,0]
    x[x<0] += 5 - ROOT
    shaft = tm.boolean.intersection([shaft,block(-5,24,-10,10,-7,7)])
    head = joint.prism(-POST-14.6,-POST-.3,joint.octagon(7.4,3.6,1.6))
    return tm.boolean.union([shaft,head])


def latch():
    return move(rot(key(),90,1),-98.05,0,0)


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


def reference_sample(df, shoulder=SHOULDER):
    # A short, paired section kept at working width by a thin bottom tie.
    # Remove a whole number of layers below the grooves for a faster print.
    # Use the actual outer slope and wall rather than the centre fork.
    points = [(54,0),(61,0)] + [(y,z+DROP[df]) for y,z in shoulder]
    points += rail_profile(df) + [(54,19.55 if df else 22)]
    ends = [tm.boolean.intersection([transverse(points,0,24,side),block(-1,25,-85,85,13,40)])
            for side in (-1,1)]
    return tm.boolean.union([*ends,block(7,17,-57,57,13,15.4)])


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


def opening(start, stop, roof):
    # Blend the sloping buttresses into the reinforced spine.
    # Round the exposed top corners while leaving the capture face intact.
    a = np.arctan2(6, 6)
    points = [(start-2, 40)]
    points += [(start-2+2*np.cos(t), roof-2+2*np.sin(t))
               for t in np.linspace(np.pi/2, 0, 12)]
    points.append((start, SPINE_TOP+6-6*np.sin(a)))
    points += [(start+6+6*(np.cos(t)+np.cos(a)), SPINE_TOP+6+6*np.sin(t))
               for t in np.linspace(-np.pi+a, -np.pi/2, 13)]
    return rib(points+[(start+stop-x,z) for x,z in points[::-1]], -85, 85)


def cradle(df):
    end = 188 if df else 130.5
    roof = (33.4 if df else 34.4)-DROP[df]
    floor = (19.55 if df else 22)-DROP[df]
    assert floor - RISE >= 2.5
    members = [block(-104,-92,-60,60,-17,-9), block(75,87,-60,60,-17,-9),
               block(-104,-92,-9,9,-17,POST)]
    cuts = [move(rot(joint.prism(-40,40,joint.octagon(4.15,3.85,1.6)),-90,1),-98.05,0,0)]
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
        seat = [*lip,(54,floor)]
        central = [(54,-17),(61,-17),(61,3.6),(79,3.6),(81,5.6),*seat]
        members.append(transverse(central,-HALF,HALF,side))
        for t in (-1,1):
            x = 16.5*t
            members.append(block(x-8.25,x+8.25,*span(60,79.5),-17,floor))
        members.append(block(-10,10,*span(60,79),-3,floor))
        cuts.extend([fork_relief(side),joint.bore(side)])
        # Keep the lower 45 degree ramp clear of the pin head. Spread
        # the load into the rail above it with a wider shoulder.
        outer = [(54,-17),(61,-17),*SHOULDER,*seat]
        # Keep both fork paths and the pin release clear. Only the outlying
        # saddles flare out below the top of the fingers.
        for lo,hi in [(-104,-72), (73,96), (147,end+4)] if df else [(-104,-72),(102,end+4)]:
            members.append(transverse(outer,lo,hi,side))

        edge = 61 if df else 63  # inner edge of the downhill stop only
        members.append(transverse([(edge,5.8),(75.2,5.8),(81,11.6),(81,17),(edge,17)],
                                  end,end+4,side))
    cuts.extend(opening(lo,hi,roof) for lo,hi in windows(df))
    if df:
        cuts.append(rib([(170,-18),(200,-18),(200,12)],-90,90))
    # Reduce the mid spans of the cross ties, preserve all corner connections.
    for x in [-98,81]:
        for s in [-1,1]:
            centre = [(10,-9), (16,-11.6)] if x<0 else [(0,-11.6)]
            poly = centre+[(46,-11.6), (54,-9), (54,0), (centre[0][0],0)]
            cuts.append(transverse(poly, x-7, x+7, s))
    return tm.boolean.difference([tm.boolean.union(members), *cuts])
