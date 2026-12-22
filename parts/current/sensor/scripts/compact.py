"""Build the 73 mm MarikoNode and gauge a shoulder-mounted factory SEN0676."""
import argparse
from functools import lru_cache
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import trimesh as tm

import build as b
import p105
from build import box, cylinder, clear, filled, blocked, ROOT

BASES = ("base", "base-four")
ASA_PARTS = ("carrier", *b.BEAMS.values(), "joint-deck", "joint-foot")
FILES = {key: "compact"+key[4:] for key in BASES}
FILES.update({key: "compact-"+key for key in ["lid","lid-outline","carrier","shoe","gland-test","key-test","receiver-test",
                  "joint-shoe","joint-deck","joint-foot", *b.BEAMS.values()]})
FILES.update({"base-b14": "base-b14", "port-test": "compact-port-test", "antenna-test": "compact-antenna-test",
              "track-test": "compact-track-test", "radar-test": "compact-seat-test"})


def compact_path(key, *, reinforced=False):
    # Keep the original part IDs embedded in the Bambu Studio projects.
    if key in (*BASES, "base-b14", "port-test", "lid", "lid-outline"):
        return b.STL / "case" / (key + ".stl")
    folder = b.STL / ("fit-tests" if key.endswith("-test") or key.startswith("joint-") else "solar")
    if key in ASA_PARTS and not reinforced:
        folder /= "a1-mini"
    return folder / (FILES[key].removeprefix("compact-") + ".stl")


CORNER_XY = (54.25,76.25)
CORNER_CLAMPS = list(b.corners(*CORNER_XY))
LID_CLAMPS = b.CLAMPS + CORNER_CLAMPS
RIM = 69.8
PCB = 40.7
PORT = 49.5
WIFI_X = -12.25
RECEIVER_X = 38
SHOE_TRAVEL = 8.25
CONNECTORS = (("LoRa",20,1), ("WiFi",WIFI_X,1))
DROP = 4.4
LOCK_Z = 7
SOLAR = (15,57)
ENTRIES = (SOLAR, (-15,57), (15,-57), (-15,-57))
# Offsets from the common hardware models, relative to the same floor plane.
TOP_SHIFT = RIM - b.RIM
BOARD_SHIFT = PCB - 46.7


def shift(mesh, dz, dy=0):
    return mesh.copy().apply_translation([0, dy, dz])


def radio_port(mesh, name):
    # The shared fittings are drawn at the original fit gauge coordinates.
    dx = WIFI_X-b.ANTENNAS["WiFi"][0] if name=="WiFi" else 0
    return advance(mesh,dx,1,PORT-b.PORT_Z)


@lru_cache(maxsize=1)
def gland_parts():
    # Trial PG7 envelope only. Jaycar specifies cable range, not panel dimensions.
    # Model a 7 mm thread through 1 mm of seal, 2 mm of case and a 3.5 mm nut.
    hex_d = 16 / np.cos(np.pi/6)
    body = tm.boolean.union([b.hex_prism(hex_d,-6,-1),cylinder(12.5,-2,6),
                             cylinder(14,-13,-5)])
    body = tm.boolean.difference([body,cylinder(5,-14,7)])
    # A fluted compression cap with a rounded nose and a continuous cable bore.
    cap = tm.creation.revolve([[2.2,-23],[5.5,-23],[7,-22.5],[8,-21],
                               [8,-20],[8.6,-19.5],[8.6,-10.5],[8,-10],
                               [7.1,-10],[7.1,-13.1],[2.2,-13.1],[2.2,-23]],sections=96)
    ribs = [cylinder(1.1,-19.4,-10.6,8.5*np.cos(a),8.5*np.sin(a))
            for a in np.arange(24)*np.pi/12]
    nut = tm.boolean.difference([b.hex_prism(hex_d,2,5.5),cylinder(12.6,1,7)])
    return [('Body',body,'343e49'),('Cap',tm.boolean.union([cap,*ribs]),'242d36'),
            ('Washer',annulus(18,12.6,-1,0),'dd963c'),('Locknut',nut,'536270')]


def gland(xy):
    return tm.util.concatenate([advance(m,*xy) for _,m,_ in gland_parts()])


def harness():
    plug = shift(b.harness()[0], BOARD_SHIFT)
    # Pass between the radar and antenna-side post, then up the outer PCB edge.
    y = b.J1[1]
    wire = b.lead([(*SOLAR,0),(*SOLAR,12),(*SOLAR,23),(47,y,23),(47,y,46),
                   (38,y,59),(-30.5,y,59),(*b.J1,51.3)])
    return plug, wire


def annulus(outer, inner, bottom, top):
    return tm.boolean.difference([cylinder(outer,bottom,top), cylinder(inner,bottom-1,top+1)])


def hardware():
    # Inspection envelopes from the DFRobot drawing. The rear opening
    # and hollow front show the PCB location. No thread teeth modelled.
    yield "FaceSeal", annulus(52,49,4,5), "df6824"
    nut = tm.creation.cylinder(radius=34, height=8, sections=6).apply_translation([0,0,-4])
    yield "Nut", tm.boolean.difference([nut,cylinder(47.81,-9,1)]), "151618"
    flange = tm.creation.cylinder(radius=35, height=18.5, sections=6).apply_translation([0,0,14.25])
    body = tm.boolean.union([flange, cylinder(52.65,23,32), cylinder(47.803,-12,5.5)])
    body = tm.boolean.difference([body,cylinder(36.6,-10,12.3),cylinder(48.95,12.3,33)])
    yield "Housing", body, "151618"
    yield "PCB", shift(b.radar_pcb(),12.3-b.RADAR_SEAT), "efad40"
    dome = tm.creation.icosphere(subdivisions=4).apply_scale([18.3,18.3,9.65])
    dome.apply_translation([0,0,-12])
    yield "Lens", tm.boolean.intersection([dome,box([40,40,10],[0,0,-17])]), "151618"


def load(directory=None, *, reinforced=False):
    parts = b.load()
    for key, filename in FILES.items():
        if directory is not None:
            m = tm.load_mesh(directory / (filename + ".stl"))
        else:
            m = tm.load_mesh(compact_path(key, reinforced=reinforced))
        if not m.is_volume or m.body_count != 1:
            raise ValueError(filename+" must be a single watertight solid")
        size = {"gland-test":[90,40,2.4], "joint-shoe":[32,20,17.8], "joint-deck":[32,27,12],"joint-foot":[32,11,12.4],
                "key-test":[10,30.2,18.1],"receiver-test":[20,17,52],
                "carrier":[160,176,20],"shoe":[88,63.2,18.1],
                "lid": [127,176,9.2], "lid-outline": [127,176,9.2], "beam": [106,97.956,12.4],
                "beam-15": [106,77.183,12.4], "beam-45": [106,148.311,12.4],
                "port-test": [72,15,38], "antenna-test": [32,21.29,36],
                "track-test": [17,34,62.6], "radar-test": [76,76,4]}.get(key, [152,177,RIM])
        np.testing.assert_allclose(m.extents,size,atol=.002)
        np.testing.assert_allclose(m.bounds[0,2],0,atol=.002)
        parts[key] = m
    return parts


def keeper_pin():
    shaft = b.end_axis(cylinder(6,-81,69),-82,LOCK_Z)
    head = b.end_axis(cylinder(12,69,73),-82,LOCK_Z)
    drill = cylinder(3.5,LOCK_Z-5,LOCK_Z+5,-82,-74)
    return tm.boolean.difference([tm.boolean.union([shaft,head]),drill])


def keeper_lock():
    # Model the closed shackle and body separately so the bore stays visible.
    bend = tm.creation.torus(6,1.5,major_sections=96,minor_sections=32)
    bend.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[0,1,0]))
    bend = tm.boolean.intersection([bend,box([4,16,10],[0,0,5])])
    bend.apply_translation([-82,-80,12.5])
    legs = [cylinder(3,-4,12.5,-82,y) for y in (-74,-86)]
    return tm.boolean.union([bend,*legs]),box([14,23,29],[-82,-80,-18.5])


def split_pin_access():
    """Swept gauges for a vertical 3.2 × 16 split pin, not a load model."""
    # Allow for the eye above the shaft and the splayed legs below.
    return (cylinder(3.2,-10,45,-82,-74), cylinder(6,LOCK_Z+3,45,-82,-74),
            box([29,3.2,12],[-82,-74,LOCK_Z-9]))


def check_head_lips(case):
    """Check the centre of each lip independently of the two side shoulders."""
    import clamp
    for y in (-37,37):
        # Full 2.4 mm return over the head's upper flat, 5.2 mm wall.
        filled(case,box([5.18,9.2,2.38],[-66.4,y,51.4]),"continuous upper M10 lip")
        # An 11 mm gauge reserves at least 0.5 mm around the 10 mm shank.
        clear(case,clamp.along_x(cylinder(11,-70,-63.79),y,44.6),"upper shank clearance")
        # Isolate a central strip so shoulder contact alone cannot pass.
        stop = box([.2,5,2.2],[-63.7,y,51.4])
        clear(case,stop,"seated head behind upper lip")
        blocked(case,advance(stop,-.2),"positive capture at top centre")


def check_mount(parts):
    case = parts["base"]
    track = parts["track-test"]
    check_head_lips(case)
    # Full roof thickness over the entire head path. Only the two remote
    # outside corners of the 34 mm wide track are rounded.
    filled(track,box([17,28,10],[0,0,57.6]),"10 mm bearing roof")
    filled(track,box([14,34,10],[1.5,0,57.6]),"full-width roof at root")
    # Check the full 16 AF head contact patch and the two new haunches
    # on a section halfway through the head. Keep the bolt flat upwards.
    flat = 16 / np.sqrt(3)
    clear(track,box([6.4,flat,.1],[.7,0,52.55]),"flat M10 seat")
    for side in (-1,1):
        filled(track,box([6.4,.2,1],[.7,side*6.6,52.1]),"hex shoulder")
        clear(track,box([6.4,.2,.1],[.7,side*5.6,52.55]),"bridge opening")
    keeper = keeper_pin()
    lock, body = keeper_lock()
    assert keeper.is_volume and keeper.body_count==1 and lock.is_volume
    np.testing.assert_allclose(keeper.bounds,[[-88,-81,1],[-76,73,13]])
    np.testing.assert_allclose(lock.bounds,[[-83.5,-87.5,-4],[-80.5,-72.5,20]],atol=.005)
    clear(keeper,lock,'shackle through pin')
    clear(keeper,body,'lock body below pin')
    clear(keeper,cylinder(3.48,0,24,-82,-74),'cross-drill')
    blocked(shift(keeper,0,1),lock,'shackle retains pin')
    # Swept volumes from the antenna end, with 0.25 mm radial allowance
    # for the shaft. The head stays outside the eye throughout insertion.
    path = b.end_axis(cylinder(6.5,-81,219),-82,LOCK_Z)
    head_path = b.end_axis(cylinder(12,69,223),-82,LOCK_Z)
    # Free shackle leg drops through the vertical hole, pivot leg outside.
    drop = box([3,15,32],[-82,-80,14])
    split = split_pin_access()
    for gauge in split:
        clear(keeper,gauge,'split pin insertion and leg clearance')
    access = (path,head_path,lock,body,drop,*split)
    for key in (*BASES, 'base-b14'):
        for sign in (-1,1):
            base = parts[key]
            profile = track.copy().apply_translation([-60.5,37*sign,0])
            region = box([17,34,62.6],[-60.5,37*sign,31.3])
            diff = b.overlap(base,region)+profile.volume-2*b.overlap(base,profile)
            np.testing.assert_allclose(diff,0,atol=.04,rtol=0)
            filled(base,box([17,14,24],[-60.5,61*sign,12]),"joined lug")
            clear(base,shift(b.pin(6.98,61*sign-8,61*sign+8),LOCK_Z-10),"lug bore")
        for item in access:
            clear(base,item,'keeper and retainer access')
        blocked(base,shift(keeper,0,-2),'head stops travel towards service ports')
        blocked(base,shift(lock,0,5.5),'shackle stops travel towards antennas')
        for side in (-1,1):
            eye = box([19,14,24],[-82,61*side,12])
            contact = tm.boolean.intersection([base,eye])
            blocked(shift(contact,1),keeper,'pin catches each rising eye')
    for plate in b.PLATES:
        wall = shift(b.bracket_mesh(parts,plate),-DROP)
        studs = shift(b.welded_bolts() if plate=="welded-plate" else b.stud_mesh(),-DROP)
        clear(case,wall,"plate")
        heads = shift(b.bridge_heads(plate),-DROP)
        clear(heads,case,"compact bridge fixing clearance")
        for travel in (0,.5,3,10,20,35,50,57,65,90):
            clear(studs,shift(case,travel),"slide")
        blocked(studs,shift(case,-1),"bearing stops")
        for m in access:
            for ob in (studs,heads,wall):
                clear(ob,m,"keeper travel and retainer clearance")
        for side in (-1,1):
            lower = tm.boolean.intersection([studs,box([14,18,16],[-82,37*side,15.6])])
            clear(lower,shift(keeper,.59),'running gap under lower stud')
            blocked(lower,shift(keeper,1.5),'retention beneath each lower stud')
    print("Passed full pin insertion, both axial stops, shackle and both lower studs on both plates.")


def check_corner_profiles(case):
    # The 1.2 mm chamfer must continue around all four radii. Sample
    # both the foot and the drafted wall below the screw recesses.
    draft = np.tan(np.deg2rad(.75))
    for z in (.01, .6, 1.2, 3, 6, 40, 50, 53.35):
        x,y,_ = case.section([0,0,1],[0,0,z]).vertices.T
        expected = 10 - (RIM-z)*draft - max(1.2-z,0)
        for sx,sy in b.corners(1,1):
            dx,dy = x*sx-44,y*sy-68
            arc = np.hypot(dx,dy)[(dx>0)&(dy>.01)]
            # Allow for chord error on the 64-sided profiles.
            assert arc.size
            np.testing.assert_allclose(arc,expected,atol=.015,
                                       err_msg=f"corner {sx,sy} at Z={z}")
    for x,y in CORNER_CLAMPS:
        skin = annulus(8.36,6.82,RIM-5.99,RIM-.01).apply_translation([x,y,0])
        filled(case,skin,"material around lid socket")


def check_outline_lid(lid, outlined):
    """The outline changes only the central print face of the shared lid."""
    def floor(mesh, depth):
        flat = np.all(np.isclose(mesh.triangles[:, :, 2], depth, atol=.002), axis=1)
        return mesh.submesh([flat], append=True)

    original = floor(lid, .8)
    outline = floor(outlined, .4)
    # One closed stroke around the crown and another around the root opening.
    assert outline.body_count == 2 and outline.euler_number == 0
    np.testing.assert_allclose(outline.bounds[:, :2], original.bounds[:, :2] + [[-.4], [.4]], atol=.01)
    np.testing.assert_allclose(outlined.volume - lid.volume, .8*original.area - .4*outline.area, atol=.2)
    filled(outlined, cylinder(92, .41, 3.19), "2.8 mm backing under outline")
    clear(b.installed_lid(outlined), b.fasteners(clamps=LID_CLAMPS), "outline lid screws")


def check(parts):
    import r16_case

    for part in r16_case.PARTS:
        r16_case.check(part, parts[part])
    lid = shift(b.installed_lid(parts['lid']),TOP_SHIFT)
    gasket = shift(b.installed_gasket(parts),TOP_SHIFT)
    screws = shift(b.fasteners(clamps=LID_CLAMPS),TOP_SHIFT)
    assert screws.body_count == 8 and screws.is_volume
    clear(lid,screws,"blind lid threads")
    clear(gasket,screws,"clamp positions outside tube")
    for xy in LID_CLAMPS:
        clear(lid,cylinder(2.62,RIM-6,RIM+1.78,*xy),"upward M3 pilot")
        filled(lid,cylinder(6,RIM+1.81,72.99,*xy),"closed skin above pilot")
        filled(lid,annulus(6,3.8,RIM-5.69,RIM).apply_translation([*xy,0]),"lid boss")
    for xy in b.SOLAR_SCREWS:
        filled(lid,cylinder(3.6,RIM+.01,72.99,*xy),"closed former lid hole")
    pcb = shift(b.pcb_gauge(),BOARD_SHIFT)
    insertion = shift(b.pcb_gauge(95),BOARD_SHIFT)
    # 21.7 mm cells/holder, 0.8 tape, and 5 mm reserved above the pack.
    pack = box([61.5,72,27.5],[0,-17.2,56.05])
    clear(pack,lid,"5 mm pack headroom")
    np.testing.assert_allclose(RIM-(PCB+1.6+22.5),5)
    # Allow four M3 x 10 socket caps for the unpopulated B14/B16 gauge.
    # Check the 3 mm clearance shanks and use thread roots in the posts.
    board_top = PCB + 1.6
    board_screws = tm.util.concatenate([
        cylinder(d,lo,hi,x,y) for x,y in b.PCB_MOUNTS.values()
        for d,lo,hi in [(2.6,board_top-10,PCB), (3,PCB,board_top), (5.5,board_top,board_top+3)]
    ])
    for obstacle in (shift(b.main_pcb(),BOARD_SHIFT),pack,lid):
        clear(board_screws,obstacle,"PCB socket cap clearance")
    trial = parts['radar-test']
    filled(trial,annulus(75.9,49.04,.001,3.999),"trial shoulder")
    clear(trial,cylinder(48.96,-1,5),"trial bore")
    # A Ø70 insertion gauge conservatively bounds all six flange corners.
    radar = cylinder(70,5,32)
    clear(radar,shift(pcb,-2.5),"board leads above radar")
    plug,wire = harness()
    glands = {xy:gland(xy) for xy in ENTRIES}
    clear(wire,glands[SOLAR],"inside gland lead")
    for x,d in [(-30,12.4),(0,12.8),(30,13.2)]:
        test = parts['gland-test']
        clear(test,cylinder(d-.04,-1,3,x,3),"test bore")
        filled(test,advance(annulus(24.9,d+.04,.001,1.999),x,3),"test seat")
        clear(test,cylinder(24.95,2.001,3,x,3),"test recess")
    for item in (plug,wire,*glands.values()):
        for obs in (pcb,pack,lid,gasket,screws,board_screws,radar):
            clear(item,obs,"solar harness")
    for key in BASES:
        case = parts[key]
        check_corner_profiles(case)
        # The end walls turn into the corner radii at |X| = 44.
        # Check the full receiver outline below the lid on all four corners.
        vx,vy,vz = case.vertices.T
        for sx in (-1,1):
            for sy in (-1,1):
                # The new corner recess also intersects the sloping rim.
                recess = np.hypot(sx*vx-CORNER_XY[0],sy*vy-CORNER_XY[1]) < 3.31
                edge = sx*vx[(sx*vx>32.5)&(sy*vy>78)&(vz<61)&~recess]
                np.testing.assert_allclose([edge.min(),edge.max()],
                                           [RECEIVER_X-5.25,RECEIVER_X+5.25],atol=.002)
                assert edge.max()<44
        # Compare the actual end walls with the print samples above their feet.
        # Re-centre the same antenna coupon on each of the two radio axes.
        for name,x,side in CONNECTORS:
            sample = parts['antenna-test'].copy()
            sample.apply_transform(np.diag([-np.sign(x),-side,1,1]))
            sample.apply_translation([x,side*78,RIM-36])
            zone = box([27.9,22.8,34],[x,side*78.5,RIM-16.9])
            if name=="WiFi":
                # The nearby lid screw and groove are fixed to the shell.
                # Compare the seat from the inner clamping face outwards.
                zone = b.end_axis(cylinder(20.9,76.61,80.01),x,PORT,side)
            section = tm.boolean.intersection([case,zone])
            # Allow for STL rounding when moving the sample back onto the case.
            delta = section.volume + b.overlap(sample,zone) - 2*b.overlap(sample,section)
            np.testing.assert_allclose(delta,0,atol=.08,err_msg=name+" sample profile")
        for item in (lid,gasket,screws,board_screws,pack,insertion,
                     b.ring(22.36,27.64,RIM-3.19,RIM+.1),
                     cylinder(70,5,90),cylinder(48.96,-13,5),plug,wire):
            clear(case,item,key+" stack")
        filled(case,trial,"reinforced radar land")
        filled(case,b.ring(22.3,27.7,RIM-4.2,RIM-3.21),"continuous gasket floor")
        for _,m,_ in hardware():
            clear(case,m,"installed radar")
        for x,y in b.PCB_MOUNTS.values():
            clear(case,cylinder(2.62,PCB-9.9,PCB+.1,x,y),"board pilot")
            filled(case,annulus(6.9,3.8,PCB-.1,PCB).apply_translation([x,y,0]),"board seat")
        for y in b.ENTRIES:
            filled(case,b.across(24,51,53.4,y,40.9),"closed former side seat")
        for xy in ENTRIES:
            filled(case,annulus(24.9,12.84,.001,1.999).apply_translation([*xy,0]),
                   "2 mm PG7 seat")
            clear(case,cylinder(24.95,2.001,10,*xy),"locknut tool clearance")
            clear(case,cylinder(21,-2,-.001,*xy),"flat outer seat")
            if xy==SOLAR or key.endswith("-four"):
                clear(case,cylinder(12.76,-1,3,*xy),"floor bore")
                clear(case,glands[xy],"PG7 fitting")
            else:
                filled(case,cylinder(16.7,.36,1.999,*xy),"solid spare pad")
                clear(case,cylinder(.25,-.1,.15,*xy),"underside drill mark")
        for inner,outer in ((21.36,22.24),(27.76,28.35)):
            filled(case,b.ring(inner,outer,RIM-3.3,RIM-.01),"continuous gasket land")
        for x,y in LID_CLAMPS:
            clear(case,cylinder(6.1,-25,RIM-9,x,y),"lid driver and head")
            clear(case,cylinder(3.55,RIM-9,RIM,x,y),"shank")
            clear(case,cylinder(6.7,RIM-6,RIM,x,y),"lid boss clearance")
            filled(case,annulus(6.5,3.7,RIM-8.5,RIM-6).apply_translation([x,y,0]),
                   "clamp web")
        # Verify an open vertical route between the rim and the skirt.
        for xy in [*b.corners(60.5,61),*b.corners(23,85)]:
            drain = cylinder(1.8,RIM-7,RIM-.01,*xy)
            clear(case,drain,"drain outlet")
            clear(lid,drain,"skirt clearance")
        for radio,x,side in CONNECTORS:
            face,land = 79,2.4
            rear = face-14
            exit_path = b.end_axis(cylinder(8,rear-12,rear),x,PORT,side)
            seat = annulus(18.9,6.58,face-land,face)
            filled(case,b.end_axis(seat,x,PORT,side),radio+" connector land")
            nut_access = b.end_axis(cylinder(18,68,face-land),x,PORT,side)
            clear(case,nut_access,"nut recess")
            clear(case,b.end_axis(cylinder(6.46,75,86),x,PORT,side),"bore")
            plug_space = b.end_axis(cylinder(24,80.01,125),x,PORT,side)
            # Gauge both limits of the pocket, then check a 30° turn is blocked.
            corners,per_flat = 13,.20
            pocket = corners + 2*per_flat/np.cos(np.deg2rad(30))
            gauge = b.hex_prism(pocket-.03,79,80)
            clear(case,b.end_axis(gauge,x,PORT,side),radio+" hex clearance")
            hex_wall = tm.boolean.difference([cylinder(15.9,79.01,79.99),
                                              b.hex_prism(pocket+.03,79,80)])
            filled(case,b.end_axis(hex_wall,x,PORT,side),radio+" anti-rotation lip")
            turned = b.hex_prism(corners,79,80,angle=0)
            blocked(case,b.end_axis(turned,x,PORT,side),radio+" anti-rotation")
            fittings = b.antenna(radio,land)
            installed = [radio_port(o,radio) for o in fittings]
            # Fit bulkheads after the PCB. Their tails overhang the edges.
            blocked(installed[0],insertion,radio+" insertion order")
            clear(*installed,radio+" coupling")
            for m in [exit_path,plug_space,*installed]:
                for obstacle in (case,lid,gasket,pcb,pack,screws,board_screws):
                    clear(m,obstacle,key+" "+radio)
        print("Passed",key,"floor entries, ports, lid, fasteners, wiring, PCB, pack and factory radar gauges.")
    # Shared checks expect the taller lid plane. Translate the installed
    # geometry together, leaving the original print meshes untouched.
    common = parts.copy()
    for name in b.BEAMS.values():
        common[name] = parts[name].copy().apply_translation([0,TOP_SHIFT,0])
    b.check_logo(common,b.installed_lid(parts["lid"]))
    check_outline_lid(parts["lid"], parts["lid-outline"])
    check_solar(parts)
    check_mount(parts)


RISE = p105.SUPPORT_Z - 73
TURNS = (0,90,-90)


def turn(obj, degrees):
    return obj.copy().apply_transform(tm.transformations.rotation_matrix(np.deg2rad(degrees),[0,0,1]))


def shoe(parts, side):
    m = parts['shoe'].copy()
    m.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    return turn(shift(m,0,99),0 if side==1 else 180)


def deck(parts):
    return shift(parts['carrier'],p105.DECK_Z)


def m3_head(seat):
    cap = cylinder(5.5,seat,seat+3)
    socket = b.hex_prism(2.5/np.cos(np.pi/6),seat+1.5,seat+4)
    return tm.boolean.difference([cap,socket])


LOCK_SEAT = 97  # 2 mm counterbore in the outer face of the shoe
LOCK_TIP = LOCK_SEAT - 16


def slide_lock(side):
    # Ø2.6 root gauges the portion threaded into the case.
    return b.end_axis(tm.boolean.union([cylinder(2.6,LOCK_TIP,89),cylinder(3,88.55,LOCK_SEAT),
                                      m3_head(LOCK_SEAT)]),side*RECEIVER_X,57.5,side)


def deck_locks(feet=False):
    """M3 retainers, with a 2.6 mm thread root through the tapped part."""
    if feet:
        seat=p105.SUPPORT_Z+6
        pin=tm.boolean.union([cylinder(3,seat-16,seat-11.2),cylinder(2.6,seat-11.2,seat),m3_head(seat)])
        return tm.util.concatenate([pin.copy().apply_translation([46.5,y,0]) for y in [-70.5,70.5]])
    pin=tm.boolean.union([cylinder(3,LOCK_TIP,88.2),cylinder(2.6,88.2,LOCK_SEAT),m3_head(LOCK_SEAT)])
    return tm.util.concatenate([b.end_axis(pin.copy(),0,p105.DECK_Z+4,s) for s in (-1,1)])


def advance(m,x=0,y=0,z=0):
    return m.copy().apply_translation([x,y,z])


def joint_samples(parts):
    runner=advance(parts['joint-shoe'].copy().apply_transform(
        tm.transformations.rotation_matrix(np.pi/2,[1,0,0])),0,99,p105.DECK_Z-6)
    ring=advance(parts['joint-deck'],0,74.5,p105.DECK_Z)
    foot=parts['joint-foot'].copy()
    foot.apply_translation([0,0,-foot.bounds[:,2].mean()])
    foot.apply_transform(tm.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
    foot=advance(foot,0,70.5,p105.SUPPORT_Z+6)
    return runner,ring,foot


def check_joint_samples(parts):
    runner,ring,foot=joint_samples(parts)
    # Same orientation and offsets as the production interfaces. The short
    # deck has the foot socket relocated along the track for the coupon.
    filled(shoe(parts,1),runner,'sample lower rail')
    filled(advance(shift(b.beam_mesh(parts,70.5),RISE),-37),foot,'sample key')
    filled(deck(parts),ring,'sample sockets')
    for dx in (0,5,16,30):
        clear(runner,advance(ring,dx),'trial lower slide')
        clear(ring,advance(foot,dx),'trial upper slide')
    for a,bearing,lock in [(runner,ring,deck_locks()),(ring,foot,advance(deck_locks(True),-37))]:
        clear(a,lock,'sample thread')
        clear(bearing,lock,'sample retainer')
        blocked(a,shift(bearing,1),'sample unfastened uplift')


WITHDRAWAL = 150  # mm outboard, leaving both shoes on the case


def check_deck(tray,shoes,fittings):
    # Only the positive X / positive Y crossing is open on both axes.
    clear(tray,box([10,18,5.5],[75,79,p105.DECK_Z+9.26]),'open carrier corner')
    filled(tray,box([5,5,6.49],[74,78,p105.DECK_Z+3.25]),'carrier corner floor')
    locks=deck_locks()
    # Installed from the open side, with the loose cable below the tray.
    for dx in [0,.2,*range(1,WITHDRAWAL,3),WITHDRAWAL]:
        m=advance(tray,dx)
        for ob in [*shoes,*fittings]:
            clear(m,ob,f'carrier travel at {dx} mm')
    clear(tray,locks,'tip clearance')
    clear(shift(tray,.5),locks,'lower lip engages before screw')
    blocked(advance(tray,1),locks,'carrier withdrawal stop')
    for side,runner in zip((-1,1),shoes):
        # The thinner lower ledge still seats the full 88 mm rail.
        filled(runner,box([87.9,6.6,4.4],[0,side*84.6,p105.DECK_Z-2.25]),'lower bearing ledge')
        blocked(runner,shift(tray,-.1),'carrier supported without retainer')
        clear(runner,shift(tray,.49),'carrier lift clearance')
        blocked(runner,shift(tray,.55),'lip holds without retainer')
        blocked(runner,advance(tray,-.1),'carrier end stop')
        for ob in fittings:
            clear(ob,b.end_axis(cylinder(7,99,190),0,p105.DECK_Z+4,side),'carrier lock driver')


def check_support(beam,rotation,ring,locks,shoes,fittings):
    """Feed the second pattern from the antenna end for either side pitch."""
    axis=np.array([0,1,0] if rotation else [1,0,0])
    clear(beam,locks,'foot pilot')
    # Verify both sides of the 12.4 mm key in the original 12.8 mm track.
    across=np.cross([0,0,1],axis)
    for side in (-1,1):
        clear(advance(beam,*(side*.19*across)),ring,'foot side clearance')
        blocked(advance(beam,*(side*.21*across)),ring,'foot side bearing')
    clear(shift(beam,.39),ring,'foot shoulder running clearance')
    clear(shift(locks,.6),ring,'foot retainer rises with key')
    blocked(shift(beam,.41),ring,'foot cannot lift without retainer')
    blocked(advance(beam,*(-.15*axis)),ring,'foot closed stop')
    blocked(advance(locks,*axis),ring,'foot withdrawal stop')
    # With the retainer entirely withdrawn the key exits through the open end.
    clear(advance(beam,*(143*axis)),ring,'spacer fully out')
    for d in [0,.2,*range(1,143,4)]:
        m=advance(beam,*(d*axis))
        for ob in [ring,*shoes,*fittings]:
            clear(m,ob,f'foot travel at {d} mm')


def check_solar(parts):
    case=parts['base']
    lid=shift(b.installed_lid(parts['lid']),TOP_SHIFT)
    cover=tm.util.concatenate([lid,shift(b.fasteners(clamps=LID_CLAMPS),TOP_SHIFT)])
    tray=deck(parts)
    check_joint_samples(parts)
    anchors=deck_locks()
    shoes=[shoe(parts,s) for s in (-1,1)]
    coupon=parts['receiver-test'].copy().apply_translation([RECEIVER_X,80,10])
    key=parts['key-test'].copy().apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    key.apply_translation([RECEIVER_X,99,32.8])
    filled(case,tm.boolean.intersection([coupon,box([18,12,48],[RECEIVER_X,83,37])]),'socket coupon')
    filled(shoes[1],key,'front key coupon')
    clear(key,coupon,'slider sample')
    clear(coupon,slide_lock(1),'trial stop pilot')
    blocked(shift(key,1),coupon,'trial uplift')
    # Include both external plug withdrawal envelopes at the R16 service end.
    fittings = [b.end_axis(cylinder(d,78.51,140),x,18.5,-1)
                for x,d in ((-18.5,30),(18.5,22))]
    for radio in b.ANTENNAS:
        fittings.extend(radio_port(p,radio) for p in b.antenna(radio,2.4))
    for _,x,s in CONNECTORS:
        fittings.append(b.end_axis(cylinder(24,80.01,125),x,PORT,s))
    # Disconnect the lead and remove only the two carrier locks. The shell,
    # lid, both shoes, side locks and connected antennas remain in place.
    # All the moving parts sit above the horizontal elbows. Sweep the
    # full Ø14 vertical whip envelopes back along the withdrawal axis.
    whip_sweeps=[]
    for name,x,side in CONNECTORS:
        height=b.ANTENNAS[name][1]
        whip_sweeps.append(box([14+WITHDRAWAL,14,height],
                               [x-WITHDRAWAL/2,119,PORT+height/2]))
    check_deck(tray,shoes,fittings)
    assert tray.bounds[0,0]+WITHDRAWAL > max(m.bounds[1,0] for m in shoes)
    for ob in (case,cover,slide_lock(-1),slide_lock(1)):
        for dx in range(0,WITHDRAWAL+1,3):
            clear(advance(tray,dx),ob,'carrier removal')
    print('Passed assembly slides, free lift and both lower rail stops.')
    for side,runner in zip((-1,1),shoes):
        lock=slide_lock(side)
        # Both M3 x 16 caps must seat on the shoe. Check driver access and
        # positive bearing, not just clearance around the shank.
        for x,z in [(side*RECEIVER_X,57.5),(0,p105.DECK_Z+4)]:
            clear(runner,b.end_axis(cylinder(6.45,LOCK_SEAT+.01,110),x,z,side),'cap recess')
            blocked(runner,b.end_axis(cylinder(5.5,LOCK_SEAT-.25,LOCK_SEAT),x,z,side),'cap seat')
        np.testing.assert_allclose(np.abs(lock.bounds[:, 1]).min(), 81, atol=0.001)
        # The shelf passes over the lid, while the two legs straddle it.
        shelf=runner.vertices[np.abs(runner.vertices[:,1])<88.5]
        np.testing.assert_allclose(shelf[shelf[:,2]>62,2].min()-lid.bounds[1,2],3,atol=.001)
        clear(case,lock,'blind side lock')
        clear(runner,lock,'M3 lock shank')
        clear(shift(runner,.7),lock,'key seats before lock shank')
        blocked(advance(runner,side),lock,'stop withdrawal')
        blocked(case,advance(runner,-.25*side),'closed slide end')
        blocked(case,shift(runner,1),'uplift shoulder')
        blocked(case,shift(runner,0,2*side),'dovetail return')
        for ob in [runner,cover,case,*fittings]:
            clear(anchors,ob,'M3 carrier locks')
            clear(tray,ob,'independent carrier')
        for ob in fittings:
            clear(ob,b.end_axis(cylinder(7,99,180),RECEIVER_X*side,57.5,side),'lock driver')
        # Slide in opposite directions to clear the Ø24 plug gauges.
        # Only the upper carrier always enters from the outboard side.
        path=[(SHOE_TRAVEL,10,z) for z in (80,50,30,20,10,5)]
        path.extend((SHOE_TRAVEL,y,0) for y in range(10,0,-1))
        path.extend((x,0,0) for x in np.linspace(SHOE_TRAVEL,0,30))
        for x,y,z in path:
            step=runner.copy().apply_translation([x*side,y*side,z])
            for obstacle in [case,cover,*fittings]:
                clear(step,obstacle,f'slide {side} at {x},{y},{z}')
    plate=p105.adapter()
    p105.check_plate(plate)
    panel,box_back,screws = p105.rim(),p105.junction(),p105.fasteners()
    step_box=next(m for n,m,_ in p105.display_parts() if n=='Junction')
    rails=tm.util.concatenate([p105.rail(1),p105.rail(-1)])
    for angle in b.BEAMS:
        plane=lambda m: shift(b.inclined(m,angle),TOP_SHIFT+RISE)
        beams=[shift(b.beam_mesh(parts,y,angle),RISE) for y in (-70.5,70.5)]
        for beam in beams:
            np.testing.assert_allclose(beam.bounds[0,2],p105.SUPPORT_Z-5,atol=.001)
        for rotation in TURNS:
            bolts=turn(deck_locks(True),rotation)
            supports=[turn(beam,rotation) for beam in beams]
            wire=p105.cable(angle,rotation,SOLAR)
            clear(wire,gland(SOLAR),"outside gland lead")
            hardware=turn(plane(p105.beam_bolts()),rotation)
            mount,skin,jbox,pins=[p105.fit(m,angle,rotation) for m in (plate,panel,box_back,screws)]
            frame=p105.fit(rails,angle,rotation)
            for ob in [tray,cover,case,*shoes,anchors,*fittings,cylinder(76,-22,0),mount,skin,pins,hardware,frame]:
                clear(wire,ob,'P105 lead')
            # Both M3 heads must be accessible before the panel slides on.
            for y in (-70.5,70.5):
                tool=turn(plane(cylinder(6,12.51,135,-18,y)),rotation)
                for ob in [mount,*fittings,*supports]:
                    clear(tool,ob,'driver for recessed frame lock')
            clear(hardware,mount,'M3 frame lock sockets')
            clear(hardware,frame,'frame hardware')
            driver=p105.fit(p105.side_pair(cylinder(8,94.6,205)),angle,rotation)
            for ob in [*fittings,*shoes,wire,case,cover,tray,*supports]:
                clear(driver,ob,'P105 release screw access')
            # Retract along the tilted channels. Slide from the accessible
            # outboard edge or service end. Lock the frame before loading the panel.
            mat=p105.transform(angle,rotation)[:3,:3]
            along=mat@np.array([1,0,0] if not rotation else [0,-1,0])
            normal=mat[:,2]
            locked=mount.copy().apply_translation(along*.85+normal*.01)
            blocked(locked,hardware,'frame cannot run past screws')
            for ob in (skin,pins,jbox,p105.fit(step_box,angle,rotation)):
                for m in [hardware,*supports]:
                    clear(m,ob,'P105 to beam assembly')
            for support in supports:
                clear(support,hardware,'M3 key pilot')
                clear(support,frame,'edge rails')
                # Check the upper key across the tilted track, with the
                # frame lifted just off its bearing surface.
                for side in (-1,1):
                    across=side*np.cross(normal,along)
                    clear(support,advance(mount,*(normal*.01+across*.19)),'head side clearance')
                    blocked(support,advance(mount,*(normal*.01+across*.21)),'head side bearing')
                blocked(support,mount.copy().apply_translation(normal*1.3),'upper dovetail uplift without screws')
                for step in (0,12,55,95,145):
                    moving=mount.copy().apply_translation(along*step+normal*.01)
                    clear(support,moving,'frame slides over both upper dovetails')
            for support,y in zip(supports,(-70.5,70.5)):
                check_support(support,rotation,tray,bolts,shoes,fittings)
                driver=turn(cylinder(7,p105.SUPPORT_Z+6.1,207,46.5,y),rotation)
                clear(support,driver,'foot driver before panel fitting')
                clear(support,wire,'lead past support')
            clear(bolts,wire,'lead past feet')
            # Sweep the whole empty frame from the free end, then the
            # long-edge runners and panel outboard. Include both antenna whips.
            sweep=box([313,174,14],[72.5,0,7]) if not rotation else box([168,319,14],[0,-72.5,7])
            loading=box([474,184,30.6],[138,0,15.3])
            for envelope in (sweep,loading):
                path=p105.fit(envelope,angle,rotation)
                for ob in [tray,*shoes,*fittings,box([50,450,500],[-133,0,180])]:
                    clear(path,ob,'P105 insertion path')
            for m in [mount,skin,jbox,p105.fit(step_box,angle,rotation),pins,hardware,*supports,bolts,frame]:
                assert m.bounds[0,2]>max(PORT+12,cover.bounds[1,2],case.bounds[1,2])
                for sweep in whip_sweeps:
                    clear(m,sweep,'antenna during loaded carrier withdrawal')
                for runner in shoes:
                    if m.bounds[0,2]<=runner.bounds[1,2]:
                        for dx in range(0,WITHDRAWAL+1,3):
                            clear(advance(m,dx),runner,'loaded carrier withdrawal')
                for ob in [tray,anchors,*shoes,cover,*fittings,box([50,450,500],[-133,0,180])]:
                    clear(m,ob,f'{angle}° tilt at {rotation}°')
            print(f'Passed P105 {angle}° tilt at {rotation}° with sealed lid, sockets, wire, bridge and loaded carrier withdrawal.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only',action='store_true')
    args = parser.parse_args()
    if args.check_only:
        b.lid_inserts(b.STL / "case")
        check(load())
        return
    with tempfile.TemporaryDirectory() as work:
        for key,name in FILES.items():
            subprocess.run([os.getenv('OPENSCAD','openscad'),'--hardwarnings','-o',
                            str(Path(work)/(name+'.stl')),'-D',f'part="{key}"',
                            str(ROOT/'src/sensor_box.scad')],check=True)
        parts = load(Path(work))
        check(parts)
        for key in FILES:
            dest = compact_path(key)
            dest.parent.mkdir(parents=True, exist_ok=True)
            parts[key].export(dest)
        b.lid_inserts(b.STL / "case", copy=True)


if __name__=='__main__':
    main()
