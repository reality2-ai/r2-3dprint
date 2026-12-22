"""Single slide-in solar cradle. +X is outboard. Print with the fork lugs down."""
from check import b, tm, np, move, rot, p105
import joint

# The rear stop is a short version of the split pin, vertical behind the sheet.
def key():
    # Printed on the same broad face as the transverse pins. A tall handle
    # blocks the entry and the sprung tips emerge underneath the centre post.
    tail = move(joint.pin(),-20,0,0)
    tail = tm.boolean.intersection([tail,b.box([42,20,14],[3,0,0])])
    head = joint.prism(-31,-17.3,joint.octagon(7.4,3.6,1.6))
    return tm.boolean.union([tail,head])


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
    points = [(54,-17),(61,-17),(61,0),(81,20),(81,roof),(lip,roof)]
    points.extend(zip(wall-run[::-1],upper+rise[::-1]))
    if df:
        # The raised seat carries the sheet outside both rows of eyelets.
        points.extend([(wall,22.5),(74.3,22.5),(74.3,lower)])
    else:
        points.append((wall,lower))
    return points+[(54,lower)]


def rails(df,x0,x1):
    for side in (-1,1):
        yz = plate(rail_profile(df),x0,x1)
        yield yz.apply_transform(np.array([[0,0,1,0],[side,0,0,0],[0,1,0,0],[0,0,0,1]]))


def rail_sample(df):
    # A short, paired section kept at working width by a thin bottom tie.
    # Remove a whole number of layers below the grooves for a faster print.
    ends = [tm.boolean.intersection([rail,block(-1,25,-85,85,13,40)])
            for rail in rails(df,0,24)]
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


def cradle(df):
    end = 188 if df else 130.5
    # A recessed floor tie at either end and a high central removable stop.
    # Leave the centre open for the panel junction, outlet and loose lead.
    members=[block(-104,-92,-60,60,-17,-9),
             block(75,87,-60,60,-17,-9),
             block(-104,-92,-9,9,-17,17)]
    cuts = [move(rot(joint.prism(-40,40,joint.octagon(4.15,3.85,1.6)),-90,1),-98.05,0,0)]
    lower = 19.55 if df else 22
    members.extend(rails(df,-104,end+4))
    for s in (-1,1):
        # Full-height end stops catch the downhill edge clear of the cable.
        members.append(block(end,end+4,min(54*s,81*s),max(54*s,81*s),17.8,29))
        for t in (-1,1):
            x = 16.5*t
            members.append(block(x-8.25,x+8.25,min(60*s,79.5*s),max(60*s,79.5*s),-17,lower))
        members.append(block(-10,10,min(60*s,79*s),max(60*s,79*s),-3,lower))
        cuts.extend([fork_relief(s),joint.bore(s)])
    if df:
        cuts.append(rib([(156,-18),(200,-18),(200,26)],-90,90))
    return tm.boolean.difference([tm.boolean.union(members),*cuts])
