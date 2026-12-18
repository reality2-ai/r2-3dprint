"""Export and check the MarikoNode fit parts. Run from any directory."""
import argparse
from itertools import product
from math import cos, radians, sin
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import manifold3d as md
import numpy as np
import trimesh as tm

ROOT = Path(__file__).resolve().parents[1]
STL = ROOT / "stl"
COMPACT_STL = STL / "compact"
RIM = 87.9
LID_TOP = RIM + 3.2
GROOVE = RIM - 3.2
SIZES = {"track-test": [17,34,67], "port-test": [82, 12, 28], "radar-test": [68, 68, 39.0], "base": [152, 171, RIM], "lid": [127, 176, 9.2],
         "base-lora": [152,171,RIM], "base-three": [152,171,RIM], "base-lora-three": [152,171,RIM],
         "gasket": [104, 152, 4], "gasket-closed": [104.457, 152.457, 3.2],
         "bracket": [53, 208, 79], "metal-bracket": [53, 208, 72], "beam": [108, 96.216, 12],
         "beam-15": [108, 70.763, 12], "beam-35": [108, 122.433, 12],
         "welded-plate": [72,208,8], "plate": [72,208,8], "rail-base": [152,171,RIM]}
BEAMS = {15: "beam-15", 25: "beam", 35: "beam-35"}
PLATES = {"welded-plate": -111, "plate": -108}
SHARED = {*PLATES, "gasket", "gasket-closed"}
# Case-side view, measured from the bottom left of the flat plate.
POD_TAPS = tuple(product((88,119),(16,67)))
BRIDGE_HOLES = tuple(product((14,44,104,164,194),(11,61))) + ((14,36),(194,36))
CENTRES = {"port-test": (0, -2), "base": (-15, 0), "bracket": (-81.5, 0), "metal-bracket": (-81.5, 0),
           "base-lora": (-15,0), "base-three": (-15,0), "base-lora-three": (-15,0), "rail-base": (-15,0), **{name: (-30,0) for name in PLATES},
           **{name: (0, -LID_TOP-SIZES[name][1]/2) for name in BEAMS.values()}}


def cylinder(diameter, z0, z1, x=0, y=0):
    return tm.creation.cylinder(radius=diameter/2, height=z1-z0, sections=128
                                ).apply_translation([x, y, (z0+z1)/2])


def box(size, centre):
    return tm.creation.box(extents=size).apply_translation(centre)


def corners(x, y):
    return product((-x, x), (-y, y))


CLAMPS = [(57,0),(-57,0),(0,81.5),(0,-81.5)]
SOLAR_SCREWS = list(corners(46.5,70.5))
# Non-plated drills from the submitted B14 (d5084df) and B16 engineering
# layout. KiCad Y increases down the board, the shell's +Y faces the antennas.
PCB_DRILLS = {"H1": (6, 117), "H2": (81, 117), "H3": (6, 20), "H4": (81, 20)}
PCB_MOUNTS = {ref: (x - 43.5, 68.5 - y) for ref, (x, y) in PCB_DRILLS.items()}


def fasteners(solar=False, foot=6, *, clamps=CLAMPS):
    # Nominal M3 socket cap, simplified thread root inside the pilot.
    bearing = LID_TOP + foot if solar else RIM - 9
    head = cylinder(5.5,bearing,bearing+3)
    socket = tm.creation.cylinder(radius=1.25/cos(radians(30)),height=2,sections=6)
    socket.apply_translation([0,0,bearing+2.5])
    cap = tm.boolean.difference([head,socket])
    if solar:
        stud = tm.boolean.union([cap,cylinder(3,RIM,bearing),cylinder(2.6,RIM-6.8,RIM)])
    else:
        cap.apply_transform(tm.transformations.rotation_matrix(np.pi,[1,0,0],[0,0,bearing]))
        stud = tm.boolean.union([cap,cylinder(3,bearing,bearing+3.3),
                                 cylinder(2.6,bearing+3.3,bearing+10)])
    return tm.util.concatenate([stud.copy().apply_translation([x,y,0])
                                for x,y in (SOLAR_SCREWS if solar else clamps)])


def overlap(a, b):
    return tm.boolean.intersection([a, b], engine="manifold").volume


def clear(a, b, label):
    if np.any(a.bounds[1] < b.bounds[0]) or np.any(b.bounds[1] < a.bounds[0]):
        return
    v = overlap(a, b)
    if abs(v) > 0.001:
        raise ValueError(f"{label} interference: {v:.4f} mm³")


def filled(a, b, label):
    missing = b.volume - overlap(a, b)
    if missing > 0.01:
        raise ValueError(f"{label} missing {missing:.4f} mm³")


def stl_path(directory, name):
    return directory / ("shared" if name in SHARED else "tall") / f"{name}.stl"


def lid_inserts(directory, *, copy=False):
    """Keep both printable sets identical to the original Heltec insert."""
    for piece in ("inlay", "root-fit"):
        source = ROOT.parent / "router-heltec/stl" / f"router-heltec-logo-{piece}.stl"
        target = directory / f"logo-{piece}.stl"
        if copy:
            shutil.copyfile(source, target)
        elif target.read_bytes() != source.read_bytes():
            raise ValueError(f"{target} differs from {source}")


def load(directory=STL, *, shared_only=False):
    parts = {}
    for name, size in SIZES.items():
        if shared_only and name not in SHARED:
            continue
        mesh = tm.load_mesh(stl_path(directory, name))
        # A hollow endless tube has separate inner and outer surfaces.
        tube = name in ("gasket", "gasket-closed")
        if not mesh.is_volume or mesh.body_count != (2 if tube else 1):
            raise ValueError(f"{name} must be a consistently wound, watertight solid")
        if tube:
            skins = mesh.split(only_watertight=False)
            assert all(m.euler_number == 0 for m in skins)
            assert sorted(np.sign(m.volume) for m in skins) == [-1, 1]
        np.testing.assert_allclose(mesh.bounds.mean(axis=0),
                                   [*CENTRES.get(name, (0, 0)), size[2]/2], atol=.002)
        np.testing.assert_allclose(mesh.extents, size, atol=.002)
        print(f"{name}: {size} mm, {mesh.volume/1000:.2f} cm³")
        parts[name] = mesh
    return parts


def installed_lid(mesh):
    # Flip the print back to its installed pose. The logo faces the bed.
    return mesh.copy().apply_transform(np.diag([1,-1,-1,1])).apply_translation([0,0,LID_TOP])


def router_inlay(piece="inlay"):
    path = ROOT.parent / "router-heltec/stl" / f"router-heltec-logo-{piece}.stl"
    # The router insert is unchanged. Its roots sit at -X on the sensor lid.
    turn = tm.transformations.rotation_matrix(-np.pi/2, [0,0,1])
    return tm.load_mesh(path).apply_transform(turn).apply_translation([0,0,LID_TOP-.8])


def check_logo(parts, lid):
    # Tree silhouette and root cutout measured on the Heltec router lid.
    floor = np.all(np.isclose(lid.triangles[:,:,2],LID_TOP-.8,atol=.002),axis=1)
    mark = lid.submesh([floor],append=True)
    assert mark.body_count == 1 and mark.euler_number == 0, "Expected the tree alone"
    np.testing.assert_allclose(mark.bounds[:,:2],[[-44.16,-40],[44.16,40]],atol=.005)
    np.testing.assert_allclose(mark.area,2589.61,atol=.1)
    filled(lid,cylinder(92,RIM+.0375,LID_TOP-.85),"continuous lid under tree")
    # The six pads deliberately interfere, three of them on the root coupon.
    roots = [(-34.75,24.74),(-44.16,0),(-34.79,-24.76)]
    leaves = [(3,40),(44.15,0),(3,-40)]
    for piece, pads in (("root-fit",roots), ("inlay",roots+leaves)):
        insert = router_inlay(piece)
        assert insert.is_volume and insert.body_count == 1
        np.testing.assert_allclose(insert.bounds[:,2],[LID_TOP-.8,LID_TOP+.4],atol=.001)
        contact = tm.boolean.intersection([insert,lid],engine="manifold")
        spots = contact.split(only_watertight=False)
        assert len(spots) == len(pads), f"Unexpected contact for {piece}"
        for xy in pads:
            spot = next(s for s in spots if np.linalg.norm(s.centroid[:2]-xy)<.5)
            assert .06 < spot.volume < .08
            np.testing.assert_allclose(spot.bounds[:,2],[LID_TOP-.6,LID_TOP],atol=.002)
    for angle in BEAMS:
        for y in (-70.5,70.5):
            clear(insert,beam_mesh(parts,y,angle),"tree and panel supports")
    print("Passed 80 mm router tree, 2.4 mm backing, six inlay grips and three trial grips.")


def installed_gasket(parts, closed=True):
    return parts["gasket-closed" if closed else "gasket"].copy().apply_translation([0,0,GROOVE])


def seal_section(parts,closed):
    # Take the same physical section for the viewer and the drawing.
    region = box([26, 12, 22], [52, 24, RIM-6])
    for name, mesh in (("Body_Wall",parts["base"]),("Lid_Lips",installed_lid(parts["lid"])),
                       ("Gasket_Tube",installed_gasket(parts,closed))):
        piece = tm.boolean.intersection([mesh,region])
        assert piece.is_volume
        lift = 7 if name == "Lid_Lips" and not closed else 0
        yield name, piece.apply_translation([-52,-24,lift-RIM+5])


def ring(inner, outer, bottom, top):
    # Independent gauges for the full perimeter, including all four bends.
    def profile(radius):
        arcs = [cylinder(2*radius, bottom, top, x, y) for x,y in corners(25,49)]
        return tm.util.concatenate(arcs).convex_hull
    return tm.boolean.difference([profile(outer),profile(inner)])


def check_rim_layers(case, name):
    # A face angle test alone accepts an inverted V with both sides at
    # 45 degrees. Check the actual material in adjacent 0.2 mm layers.
    solid = md.Manifold(md.Mesh(np.array(case.vertices, dtype=np.float32),
                                np.array(case.faces, dtype=np.uint32)))
    if solid.is_empty() or solid.status() != md.Error.NoError:
        raise ValueError(f"{name} cannot be sliced for the rim check")
    # Only the four screw counterbores have designed bridges. Allow the
    # extrusion to wrap around each opening on the rising outside wall.
    heads = [md.CrossSection.circle(3.6, 64).translate(xy) for xy in CLAMPS]
    below = solid.slice(69.1)
    for i in range(1, 76):
        z = 69.1 + i * .2
        layer = solid.slice(z)
        # 0.2 mm horizontal advance at 45°, plus STL rounding allowance.
        free = layer - below.offset(.205)
        if 75.5 <= z <= 79.5:
            for head in heads:
                free = free - head
        if free.area() > .01:
            raise ValueError(f"{name} unsupported rim at Z={z:.1f}: {free.area():.3f} mm²")
        below = layer


def check_flare(case, name):
    check_rim_layers(case, name)
    # Ignore the port seats below the flare. A 45° slope has a downward
    # normal component of sqrt(0.5). Allow for the polygonal corner chords.
    above = case.triangles_center[:, 2] >= 71.5
    steep = case.face_normals[:, 2] < -.715
    # The four head seats are short, intentional bridges.
    x,y,_ = case.triangles_center.T
    seats = np.logical_or.reduce([np.hypot(x-a,y-b)<3.31 for a,b in CLAMPS])
    unsupported = case.area_faces[above & steep & ~seats].sum()
    if unsupported > .1:
        raise ValueError(f"{name} rim overhang: {unsupported:.3f} mm²")
    # The boss-free rim must continue out to each straight side even
    # between screws. Probe just below the pilot floors.
    for side in (-1, 1):
        filled(case, box([1,135,.5],[60.4*side,0,80]), "long rim")
        filled(case, box([86,1,.5],[0,84.9*side,80]), "end rim")


def check_seal(parts, lid):
    free, closed = installed_gasket(parts,False), installed_gasket(parts)
    np.testing.assert_allclose(free.volume,closed.volume,rtol=.003)
    np.testing.assert_allclose([free.bounds[1,2],closed.bounds[1,2]],[RIM+.8,RIM],atol=.001)
    clear(lid,closed,"compressed tube")
    blocked(lid,free,"tube squeeze")
    filled(lid,ring(24,26,RIM+.01,RIM+.6),"continuous lid face")
    filled(lid,ring(19.3,20.7,RIM-2.9,RIM+.05),"continuous inner lip")
    # Below the inner lip the skirt must still form one unbroken loop.
    skirt = tm.boolean.intersection([lid,box([140,180,2.8],[0,0,RIM-4.55])])
    loops = skirt.split(only_watertight=False)  # skirt and four hollow lid bosses
    assert len(loops) == 5 and all(m.is_volume and m.euler_number == 0 for m in loops)
    np.testing.assert_allclose(skirt.extents,[127,176,2.8],atol=.01)
    for z in (GROOVE+.01,RIM-.1):
        filled(closed,ring(24.5,25.5,z,z+.09),"tube contact band")
    clear(closed,ring(24.5,25.5,GROOVE+1.1,GROOVE+2.1),"hollow core")
    for name in ("base","base-lora","rail-base","base-three","base-lora-three"):
        case = parts[name]
        check_flare(case,name)
        clear(case,lid,"both lid lips")
        clear(case,free,"loose tube")
        clear(case,closed,"closed tube")
        clear(case,ring(22.36,27.64,GROOVE+.01,RIM+.1),"open runnel")
        filled(case,ring(22.3,27.7,GROOVE-1,GROOVE-.01),"groove floor")
        for a,b in ((21.36,22.24),(27.76,28.35)):
            filled(case,ring(a,b,GROOVE-.1,RIM-.01),"unbroken rim land")
        for x,y in CLAMPS:
            # Clear the head and a straight Allen key from below, with the
            # socket outside the tube. The lid boss stops just short of its seat.
            clear(case,cylinder(6.1,-25,RIM-9,x,y),"underside driver and head")
            clear(case,cylinder(3.55,RIM-9,RIM,x,y),"clamp shank")
            clear(case,cylinder(6.7,RIM-6,RIM,x,y),"boss socket")
            filled(case,tm.boolean.difference([cylinder(6.6,RIM-8.5,RIM-6,x,y),
                                              cylinder(3.7,RIM-9,RIM,x,y)]),"clamp web")
            for sign in (-1,1):
                centre = [x,y+sign*2.3] if x else [x+sign*2.3,y]
                filled(case,box([.5,.5,.1],[*centre,RIM-8.95]),"head bearing")
        for x,y in SOLAR_SCREWS:
            bottom = RIM - 10
            clear(lid,cylinder(3.55,RIM-1.9,LID_TOP+.9,x,y),"lid clearance bore")
            clear(case,cylinder(2.62,bottom+.05,RIM+.1,x,y),"lid pilot")
            filled(case,cylinder(8,bottom-.6,bottom-.1,x,y),"blind pilot bottom")
    for solar in (False,True):
        screws = fasteners(solar)
        assert screws.body_count == 4 and screws.is_volume
        for obstacle in (parts["base"], parts["base-lora"], parts["rail-base"], lid, closed):
            clear(obstacle,screws,"screw seating and gasket separation")
    for x,y in CLAMPS:
        clear(lid,cylinder(2.62,RIM-6,RIM+1.78,x,y),"upward M3 pilot")
        filled(lid,cylinder(6,LID_TOP-1.35,LID_TOP-.01,x,y),"closed lid skin")
        filled(lid,tm.boolean.difference([cylinder(6,RIM-5.69,RIM,x,y),
                                         cylinder(3.8,RIM-6,RIM+.1,x,y)]),"lid boss")
    print("Passed four independent lid clamps and four solar screws.")
    print("Passed sloped rim layers, blind clamps, continuous seal lands, tube core and nominal 20% squeeze.")


def pcb_gauge(top=48.3):
    # The corner clip overestimates the actual outline and fills the waist.
    points = [[sx*x, sy*y, z] for sx, sy in corners(1, 1)
              for x, y in [(43.5, 56.5), (31.5, 68.5)] for z in (46.7, top)]
    return tm.convex.convex_hull(np.array(points))


def main_pcb():
    holes = [cylinder(3.2, 46, 49, x, y) for x, y in PCB_MOUNTS.values()]
    return tm.boolean.difference([pcb_gauge(), *holes])


def bracket_mesh(parts, name="welded-plate"):
    if name in PLATES:
        m = parts[name].copy().apply_translation([0,0,PLATES[name]])
        return m.apply_transform(tm.transformations.rotation_matrix(radians(90), [0,1,0]))
    return parts[name].copy().apply_translation([0, 0, -6])


def beam_mesh(parts, y, angle=25):
    m = parts[BEAMS[angle]].copy()
    m.apply_translation([0, 0, -m.bounds[:,2].mean()])
    m.apply_transform(tm.transformations.rotation_matrix(radians(-90), [1, 0, 0]))
    return m.apply_translation([0, y, 0])


def inclined(m, angle=25):
    m.apply_transform(tm.transformations.rotation_matrix(radians(angle), [0, 1, 0]))
    return m.apply_translation([0, 0, LID_TOP+33+90*sin(radians(angle))])


PORT_Z = 61.5  # All three bulkhead axes, measured from the flat bed
PORT_RIM = 16
ANTENNAS = {"LoRa": (20,150), "WiFi": (-20,110)}


def end_axis(mesh, x, z, side=1, y=0):
    mesh.apply_transform(tm.transformations.rotation_matrix(radians(-90*side), [1,0,0]))
    return mesh.apply_translation([x,y,z])


def coax(d, y0, y1, x):
    return end_axis(cylinder(d, y0, y1), x, PORT_Z)


def hex_prism(corners_d, start, stop, angle=30):
    prism = tm.creation.cylinder(radius=corners_d/2, height=stop-start, sections=6)
    prism.apply_transform(tm.transformations.rotation_matrix(radians(angle), [0,0,1]))
    return prism.apply_translation([0,0,(start+stop)/2])


def m8_fitting(land=4):
    # Trial Ø8 barrel, 11 mm across corners and 6 mm exposed for the cap.
    return end_axis(tm.boolean.union([cylinder(8,64,87), cylinder(16,74-land,78-land),
                                      hex_prism(11,78,81)]), -20, PORT_Z, -1)


def check_port(part, label, x, y, z, side, bore, corners_d):
    # Probe from outside. A rotated hex must foul the six flats.
    def place(mesh):
        return end_axis(mesh, x, z, side, y)

    clear(part, place(cylinder(bore-.04,-5,2)), label+" through bore")
    seat = tm.boolean.difference([cylinder(19.8,-4,0), cylinder(bore+.08,-5,1)])
    filled(part, place(seat), label+" flat clamping faces")
    pocket = corners_d + .4/cos(radians(30))
    clear(part, place(hex_prism(pocket-.03,0,2)), label+" hex clearance")
    collar = tm.boolean.difference([cylinder(PORT_RIM-.1,.01,1.59), hex_prism(pocket+.03,0,2)])
    filled(part, place(collar), label+" hex walls")
    blocked(part, place(hex_prism(corners_d,0,1.6,angle=0)), label+" anti-rotation")
    clear(part, place(cylinder(PORT_RIM,1.61,3)), label+" outer face")


def check_service(parts, lid):
    fitting = m8_fitting()
    # Reserve room for the repository's Ø14.8 cap and a Ø24 service plug.
    access = end_axis(cylinder(24,81,125), -20, PORT_Z, -1)
    # Keep clearance above the collar, including the underside of the flare.
    skirt_gap = box([16, 1.6, .38], [-20, -78.8, PORT_Z+PORT_RIM/2+.2])
    clear(lid, skirt_gap, "M8 skirt clearance")
    for name in ("base", "base-lora", "rail-base"):
        case = parts[name]
        clear(case, skirt_gap, name+" M8 collar clearance")
        check_port(case, name+" M8", -20, -78, PORT_Z, -1, 8.4, 11)
        clear(case, fitting, name+" M8 fitting")
        clear(case, access, name+" M8 plug")
    # B14 and B16 J12 footprint bounds in KiCad: X 29.88–35.42,
    # Y 130.28–134.83. Keep a vertical path for the power plug.
    j12 = box([5.54,4.55,20], [32.65-43.5,68.5-132.555,48.3+10])
    for obstacle in (lid, installed_gasket(parts), pcb_gauge(), radar_pcb(), j12,
                     box([61.5,72,27.5],[0,-17.2,62.05]), bracket_mesh(parts), padlock()[1]):
        clear(obstacle, fitting, "M8 fitting")
        clear(obstacle, access, "M8 access")
    for angle in BEAMS:
        clear(beam_mesh(parts, -70.5, angle), access, "M8 plug and spacer")
        clear(inclined(box([180,200,6],[0,0,3]), angle), access, "M8 plug and panel")
    check_port(parts["port-test"], "trial M8", -26, 0, 15, 1, 8.4, 11)
    check_port(parts["port-test"], "trial RP-SMA", 0, 0, 15, 1, 6.5, 13)
    print("Passed M8, service access and both connector test pockets.")


# WISKA EMT 16 LG. The two J1 pads are at board (13,41.5) and (13,43).
J1 = (-30.5,26.25)
ENTRIES = (J1[1],-17,-47)


def across(d,x0,x1,y,z=59):
    m = tm.creation.cylinder(radius=d/2,height=x1-x0,sections=64).apply_translation([0,0,(x0+x1)/2])
    m.apply_transform(tm.transformations.rotation_matrix(radians(90),[0,1,0]))
    return m.apply_translation([0,y,z])


def membrane(y):
    # Nominal envelope, with the flexible retention detail omitted.
    return tm.boolean.union([across(16,44.5,54,y),across(21,54,55.5,y)])


def lead(points, diameter=4):
    # Round a trial lead in space. The older case uses XZ points at J1.
    path = np.array(points,dtype=float)
    if path.shape[1] == 2:
        path = np.insert(path,1,J1[1],axis=1)
    for _ in range(3):
        a,b = path[:-1],path[1:]
        path = np.vstack([path[0],np.stack([.75*a+.25*b,.25*a+.75*b],axis=1).reshape(-1,3),path[-1]])
    t = np.gradient(path,axis=0)
    t /= np.linalg.norm(t,axis=1)[:,None]
    verts,faces = [],[]
    n = 16
    # Carry the section normal around bends, including the vertical entry.
    normal = np.array([0.,1.,0.])
    for i,(point,tangent) in enumerate(zip(path,t)):
        normal -= tangent * (normal @ tangent)
        normal /= np.linalg.norm(normal)
        side = np.cross(tangent,normal)
        for j in range(n):
            a = radians(360*j/n)
            verts.append(point + (diameter/2)*(cos(a)*normal + sin(a)*side))
            if i:
                k,l = i*n+j,i*n+(j+1)%n
                faces.extend([[k-n,l-n,l],[l,k,k-n]])
    last = len(verts)-n
    for j in range(1,n-1):
        faces.extend([[0,j+1,j],[last,last+j,last+j+1]])
    wire = tm.Trimesh(verts,faces)
    assert wire.is_volume
    return wire


def harness():
    plug = box([6,5,9],[*J1,52.8])
    wire = lead([(54,59),(37,59),(25,71),(-30.5,71),(-30.5,57.3)])
    return plug,wire


def panel_lead(angle):
    # Drop below the entry outside the case before rising to the panel.
    p = inclined(box([1,1,1],[30,J1[1],0]),angle).centroid
    return lead([(54,59),(64,59),(76,34),(96,34),(96,92),(p[0],p[2]-22),(p[0],p[2])])


def check_entries(parts,lid):
    def gauge(case, place, opened):
        clear(case,place(cylinder(23,-4.1,-2.01)),"snap clearance")
        clear(case,place(cylinder(22,.01,2)),"flat outer seat")
        ring = tm.boolean.difference([cylinder(23.8,-2,0),cylinder(16.65,-3,1)])
        filled(case,place(ring),"2 mm membrane land")
        if opened:
            clear(case,place(cylinder(16.54,-6,2)),"membrane bore")
        else:
            filled(case,place(cylinder(16.7,-2,-.36)),"solid drill pad")
            clear(case,place(cylinder(.25,-.15,.1)),"spotting mark")

    gauge(parts['port-test'],lambda m:end_axis(m,26,15),True)
    plug,wire = harness()
    pack = box([61.5,72,27.5],[0,-17.2,62.05])
    for name in ('base','base-lora','rail-base','base-three','base-lora-three'):
        case = parts[name]
        for y in ENTRIES:
            def place(m):
                m.apply_transform(tm.transformations.rotation_matrix(radians(90),[0,1,0]))
                return m.apply_translation([54,y,59])
            opened = y==J1[1] or name.endswith('-three')
            gauge(case,place,opened)
            if opened:
                clear(case,membrane(y),"seated membrane")
        for piece in (plug,wire):
            clear(case,piece,"solar harness entry")
    # The pre-opened variants must differ solely inside the two spare bores.
    for name in ('base','base-lora'):
        a,b = parts[name],parts[name+'-three']
        bores = tm.util.concatenate([across(16.6,48,56,y) for y in ENTRIES[1:]])
        expected = tm.boolean.difference([a,bores])
        diff = b.volume+expected.volume-2*overlap(expected,b)
        assert abs(diff)<.5, (name,diff)
    for item in (plug,wire,*map(membrane,ENTRIES)):
        for obstacle in (pcb_gauge(),pack,lid,installed_gasket(parts),fasteners()):
            clear(item,obstacle,"entry and internal hardware")
    for angle in BEAMS:
        cable = panel_lead(angle)
        for obstacle in (lid,parts['base'],fasteners(),beam_mesh(parts,70.5,angle),
                         beam_mesh(parts,-70.5,angle)):
            clear(obstacle,cable,"panel lead and drip loop")
    print("Passed J1 route, three membrane seats, two blind pads and panel lead at all tilts.")


def antenna(radio, land=4):
    # Nominal hardware envelopes. The pigtail routes depend on the connectors.
    x, height = ANTENNAS[radio]
    fitting = tm.boolean.union([coax(6.2,64,88,x), coax(13,75-land,78-land,x), end_axis(hex_prism(13,78,81), x, PORT_Z)])
    tip = tm.creation.revolve([(0,0),(7,0),(7,24),(4.5,height),(0,height)],sections=64)
    tip.apply_translation([x,118,PORT_Z])
    elbow = tm.creation.icosphere(radius=7).apply_translation([x,118,PORT_Z])
    whip = tm.boolean.union([coax(14,81,95,x), coax(10,94,118,x), elbow, tip])
    return fitting, tm.boolean.difference([whip, coax(6.3,80,88.1,x)])


def check_antenna(parts, lid):
    filled(parts["base-lora"],coax(8,75,77,-20),"unpierced Wi-Fi position")
    obstacles = [lid,pcb_gauge(),box([61.5,72,27.5],[0,-17.2,62.05]),pin(6.5,22,120),
                 fasteners(),fasteners(True),installed_gasket(parts)]
    for radio,(x,_) in ANTENNAS.items():
        fitting,whip = antenna(radio)
        for name in (("base","base-lora") if radio=="LoRa" else ("base",)):
            check_port(parts[name], name+" "+radio, x, 78, PORT_Z, 1, 6.5, 13)
            clear(parts[name],fitting,radio+" fitting")
            clear(parts[name],whip,radio+" elbow")
        clear(fitting,whip,radio+" coupling")
        for item in (fitting,whip):
            for obstacle in obstacles:
                clear(item,obstacle,radio+" hardware")
            for angle in BEAMS:
                for y in (-70.5,70.5):
                    clear(item,beam_mesh(parts,y,angle),radio+" and spacer")
                # Reserve 10 mm past the end of the 200 mm panel.
                clear(item,inclined(box([180,220,7],[0,0,3.5]),angle),radio+" and panel")
        obstacles.extend((fitting,whip))
    print("Passed LoRa and Wi-Fi seats, fittings, lid, clamps and whips at all tilts.")


def blocked(a, b, label):
    if overlap(a, b) < 1:
        raise ValueError(f"Missing mechanical stop: {label}")


def welded_bolts():
    # M10 x 40, 16 across flats. Clock a flat upwards at each closed stop.
    head = tm.creation.cylinder(radius=8/cos(radians(30)), height=6.4, sections=6)
    head.apply_transform(tm.transformations.rotation_matrix(radians(30), [0,0,1]))
    bolt = tm.boolean.union([cylinder(10,-103,-63),head.apply_translation([0,0,-59.8])])
    bolt.apply_transform(tm.transformations.rotation_matrix(radians(90), [0,1,0]))
    return tm.util.concatenate([bolt.copy().apply_translation([0,y,z])
                                for y,z in product((-37,37), (20,49))])


def stud_mesh():
    # Envelopes in X, turned from the same dimensions as mount.scad.
    section = [(0,-100),(5,-100),(5,-72),(9,-72),(9,-70),(5,-70),
               (5,-62),(9,-62),(9,-60),(5.25,-60),(5.25,-56.7),(0,-56.7)]
    stack = tm.creation.revolve(section, sections=96)
    stack.apply_transform(tm.transformations.rotation_matrix(radians(90), [0, 1, 0]))
    return tm.util.concatenate([stack.copy().apply_translation([0,y,z])
                                for y,z in product((-37,37), (20,48))])


def pin(d=6, start=22, end=72):
    shaft = cylinder(d, start, end)
    shaft.apply_transform(tm.transformations.rotation_matrix(radians(-90), [1, 0, 0]))
    return shaft.apply_translation([-82, 0, 10])


def padlock():
    # Lower leg passes through the -Y lug. Upper leg closes over the spacer.
    leg = pin(6, -71, -27)
    arc = tm.creation.torus(10, 3).apply_transform(tm.transformations.rotation_matrix(radians(90), [0, 1, 0]))
    arc = tm.boolean.intersection([arc, box([10, 16, 26], [0, 8, 0])])
    arc.apply_translation([-82, -27, 20])
    metal = tm.util.concatenate([leg, leg.copy().apply_translation([0, 0, 20]), arc])
    return metal, box([17, 17, 37], [-82, -79.5, 20])


def track_sections(parts, hardware=None):
    # Two orthogonal cuts of the same seated upper bolt, at the same scale.
    # Work in the test piece's coordinates. Face both cuts towards -Y.
    if hardware is None:
        hardware = [welded_bolts()]
    local = [piece.copy().apply_translation([60.5,-37,0]) for piece in hardware]
    front = box([2,36,36],[.7,0,49])
    plan = box([30,36,1],[-6,0,49])
    for part in (parts["track-test"], *local):
        stop = tm.boolean.intersection([part,front])
        stop.apply_transform(tm.transformations.rotation_matrix(radians(-90), [0,0,1]))
        stop.apply_translation([-21,.7,-49])
        slot = tm.boolean.intersection([part,plan])
        slot.apply_transform([[0,1,0,21],[0,0,1,-49],[1,0,0,6],[0,0,0,1]])
        yield slot if stop.is_empty else tm.util.concatenate([stop,slot])


def check_tracks(parts):
    # The full-height print sample repeats one of the two closed tracks.
    sample = parts["track-test"]
    filled(sample, box([17,34,10],[0,0,62]), "full-width 10 mm stop")
    for sign in (-1,1):
        filled(sample, box([17,7,57],[0,13.5*sign,28.5]), "track side wall")
        filled(sample, box([5.2,3.4,57],[-5.9,8.25*sign,28.5]), "retaining lip")
        filled(sample, box([7,1,1],[.7,9*sign,56.4]), "stop reinforcement")
    clear(sample, box([5.4,12.9,58],[-5.9,0,28]), "straight shank slot")
    clear(sample, box([6.6,19.9,55],[.85,0,26.5]), "parallel head slot")

    # A convex swept volume covers all travel from seated to fully clear.
    # The lower bolt follows the same path. Allow ±0.5 mm in X and Y
    # simultaneously, keeping the upper bearing flat at the design height.
    head = hex_prism(16/cos(radians(30)), -63, -56.6)
    head.apply_transform(tm.transformations.rotation_matrix(radians(90),[0,1,0]))
    head.apply_translation([60.5,0,49])
    path = np.vstack([head.vertices+[dx,dy,dz] for dx,dy in corners(.5,.5)
                      for dz in (0,-90)])
    clear(sample, tm.convex.convex_hull(path), "swept M10 head with clearance")
    for name in ("base", "base-lora", "base-three", "base-lora-three"):
        for y in (-37,37):
            centre = [-60.5,y,0]
            track = sample.copy().apply_translation(centre)
            region = box([17,34,67],[-60.5,y,33.5])
            # Compare material in both directions. STL coordinate rounding at
            # the curved corners differs between the centred sample and case.
            actual = overlap(parts[name], region)
            difference = actual + sample.volume - 2*overlap(parts[name], track)
            np.testing.assert_allclose(difference, 0, atol=.04, rtol=0,
                                       err_msg=name+" track profile")
        for sign in (-1, 1):
            # Span the join at |Y| = 54, from the track side wall into the
            # lug. Check the complete 20 mm height and both Ø7 bores.
            y = sign * 58
            filled(parts[name], box([17, 9, 20], [-60.5, sign*57.5, 10]),
                   name+" continuous track-to-lug joint")
            eye = box([22, 8, 20], [-80, y, 10])
            filled(parts[name], tm.boolean.difference([eye, pin(7.02, y-5, y+5)]),
                   name+" keeper or padlock lug")
            clear(parts[name], pin(6.98, y-5, y+5), name+" lug bore")
    print("Passed full-width stops, T-slot shoulders, M10 head travel and joined locking lugs.")


def check_bridge_holes(plate,name,studs):
    # Check every option with the case removed for socket access.
    assert len(set(BRIDGE_HOLES))==12
    assert plate.euler_number==2-2*(len(BRIDGE_HOLES)+len(POD_TAPS)+(4 if name=="plate" else 0))
    face = PLATES[name]+8
    for u,v in BRIDGE_HOLES:
        def place(m):
            m.apply_transform(tm.transformations.rotation_matrix(radians(90),[0,1,0]))
            return m.apply_translation([0,u-104,v-6])
        clear(plate,place(cylinder(8.55,face-9,face+1)),"M8 through bore")
        land = tm.boolean.difference([cylinder(18,face-7.99,face-.01),
                                      cylinder(8.65,face-9,face+1)])
        filled(plate,place(land),"M8 washer seat")
        clear(studs,place(cylinder(22,face,face+55)),"bridge socket access")


def bridge_heads(name):
    # Ø18 × 8 envelope for head and washer, measured from the front surface.
    face = PLATES[name]+8
    head = cylinder(18,face,face+8).apply_transform(
        tm.transformations.rotation_matrix(radians(90),[0,1,0]))
    return tm.util.concatenate([head.copy().apply_translation([0,u-104,v-6])
                                for u,v in BRIDGE_HOLES])


def check_plate(parts, name):
    welded = name == "welded-plate"
    plate, base = bracket_mesh(parts, name), parts["base"]
    studs = welded_bolts() if welded else stud_mesh()
    check_bridge_holes(plate,name,studs)
    heads = bridge_heads(name)
    for item in (base,pin(6.5,22,120),*padlock()):
        clear(heads,item,"bridge fixing clearance")
    if welded:
        for y,z in product((-37,37),(20,49)):
            filled(plate, box([8,10,10],[-107,y,z]), "solid weld landing")
            filled(studs, box([39.9,6,6],[-83,y,z]), "bolt projection")
        for y in (-37,37):
            filled(studs, box([6,9,.2],[-59.8,y,56.9]), "upper bolt flat")
            filled(base, box([6,9,.2],[-59.8,y,57.1]), "track bearing")
    else:
        for y,z in product((-37,37),(20,48)):
            core = cylinder(4.9, -110, -98).apply_transform(tm.transformations.rotation_matrix(radians(90), [0,1,0]))
            clear(plate,core.apply_translation([0,y,z]),"M6 tap pilot")
    clear(plate, base, "backplate gap")
    for travel in [0, .5, 3, 10, 20, 35, 50, 57, 65, 90]:
        clear(studs, base.copy().apply_translation([0, 0, travel]), f"stud travel {travel}")
    for shift in ([0,0,-1],[3,0,0],[-3,0,0]):
        blocked(studs, base.copy().apply_translation(shift), "side capture or top stops")
    for m in [pin(6.5,22,120),*padlock()]:
        clear(studs, m, "hardware and spacers")
        clear(base, m, "keeper/lock fit")
        clear(plate, m, "hardware and plate")
    for shaft in (pin(),padlock()[0]):
        blocked(studs, shaft.copy().apply_translation([0,0,4]), "retainer below spacer")
        blocked(base.copy().apply_translation([0,0,3]), shaft, "lug retention")
    print(f"Passed {name}, slide, bearing stops, keeper and independent shackle.")


def shackle():
    leg = cylinder(6, -18, 18).apply_transform(tm.transformations.rotation_matrix(radians(90), [1, 0, 0]))
    return leg.apply_translation([-82, -68, 10])


def rail_padlock():
    # Representative 6 mm shackle, 20 mm centre spacing, along the bridge.
    leg = shackle().apply_translation([0, -6.5, 0])
    arc = tm.creation.torus(10, 3).apply_transform(tm.transformations.rotation_matrix(radians(90), [0, 1, 0]))
    arc = tm.boolean.intersection([arc, box([10, 16, 30], [0, 8, 0])])
    arc.apply_translation([-82, -56.5, 0])
    metal = tm.util.concatenate([leg, leg.copy().apply_translation([0, 0, -20]), arc])
    return metal, box([17, 17, 37], [-82, -87, -1])


def rail_pin(d=5, start=15, end=64):
    shaft = cylinder(d, start, end)
    shaft.apply_transform(tm.transformations.rotation_matrix(radians(-90), [1, 0, 0]))
    return shaft.apply_translation([-65, 0, 60.5])


def check_rail_mount(parts, lid, name):
    bracket, base = bracket_mesh(parts, name), parts["rail-base"]
    clear(bracket, base, "seated tracks")
    clear(bracket, lid, "skirt and rail bracket")
    clear(bracket, box([108, 156, 18], [0, 0, -9]), "unsupported bottom")
    for y, z in product((-90, 90), (5, 55)):
        bore = cylinder(8.5, -10, 10).apply_transform(tm.transformations.rotation_matrix(radians(90), [0, 1, 0]))
        clear(bracket, bore.apply_translation([-104, y, z]), "horizontal anchor")
    finger = box([12, 14, 19], [-63, 57, 65.5])
    if name == "bracket":
        released = tm.boolean.difference([bracket, finger])
        blocked(bracket, base.copy().apply_translation([0, 0, 2]), "snap catch")
    else:
        released = bracket
        clear(bracket, rail_pin(5.5, 15, 130), "pin insertion")
        clear(base, rail_pin(5.5, 15, 130), "pin access")
        clear(lid, rail_pin(5.5, 15, 130), "pin removal")
        blocked(base.copy().apply_translation([0, 0, 2]), rail_pin(), "pin retention")
        blocked(bracket, rail_pin().apply_translation([0, 0, 1]), "pin bearing")
    blocked(bracket, base.copy().apply_translation([0, 0, -1]), "side stops")
    blocked(bracket, base.copy().apply_translation([3, 0, 0]), "dovetail capture")
    for travel in [0, 1, 5, 10, 20, 35, 50, 57, 65, 74, 85]:
        clear(released, base.copy().apply_translation([0, 0, travel]), f"vertical slide {travel}")
    for piece in rail_padlock():
        clear(bracket, piece, "padlock and bracket")
        clear(base, piece, "padlock and case")
    blocked(base.copy().apply_translation([0, 0, 3]), shackle(), "lock with latch released")
    blocked(bracket, shackle().apply_translation([0, 0, 2]), "fixed lock eye")
    print(f"Passed {name} alternative rail checks.")


def check_panel(parts, lid, angle):
    bracket = bracket_mesh(parts)
    panel = inclined(box([180, 200, 6], [0, 0, 3]), angle)
    # The earlier plates sit 3 mm closer, so check the limiting bridge face.
    clear(panel, box([50, 450, 500], [-133, 0, 180]), "bridge face")
    clear(bracket, lid, "lid and bracket")
    # Long panel edges must stay horizontal, with the bridge edge higher.
    edge = panel.vertices[np.isclose(panel.vertices[:,0],panel.bounds[0,0])]
    assert np.ptp(edge[:,1]) > 199.99 and np.ptp(edge[:,2]) < .001
    np.testing.assert_allclose(edge[0,2] - panel.bounds[0,2], 180*sin(radians(angle)))
    drivers = tm.util.concatenate([cylinder(6.1,-25,RIM-9,x,y) for x,y in CLAMPS])
    for item in (bracket,welded_bolts(),pin(),*padlock()):
        clear(item,drivers,"underside tool access with bracket fitted")
    for y in (-70.5, 70.5):
        beam = beam_mesh(parts, y, angle)
        clear(beam,fasteners(True),"solar screw heads")
        clear(beam, lid, "beam foot")
        clear(beam, bracket, "beam and bracket")
        clear(beam, panel.copy().apply_translation([0, 0, .002]), "panel plane")
        for x in (-46.5, 46.5):
            clear(beam, cylinder(3.55, LID_TOP-.1, LID_TOP+6.9, x, y), "shared lid screws")
            clear(beam, cylinder(7.8, LID_TOP+6.1, 210, x, y), "driver path")
        for x in (-24, 24):
            clear(beam, inclined(cylinder(4.5, -11, 1, x, y),angle), "frame fastener")
            clear(beam, inclined(cylinder(8, -12, -8.01, x, y),angle), "M4 head")
            filled(beam, inclined(box([2, 4, .5], [x+5, y, -.35]),angle), "panel bearing")
    print(f"Passed {angle}° tilt, bridge clearance, screw access and panel seating.")


def check_floor(base):
    # Cover the drafted cavity footprint, including its rounded corners.
    corners_xy = [cylinder(11.6, 0, 2.4, x, y) for x, y in corners(44, 68)]
    shoulder = tm.boolean.difference([tm.util.concatenate(corners_xy).convex_hull,
                                      cylinder(56, -1, 4)])
    filled(base, shoulder, "full floor outside lens")


# Independent nominal heights above the common print plane.
LENS_EDGE = 9.65
LENS_FACE = 11.65
RADAR_SEAT = 34.05


def radar_pcb():
    holes = [cylinder(2.6, RADAR_SEAT-1, RADAR_SEAT+2, x, y) for x, y in corners(15.5, 15.5)]
    return tm.boolean.difference([box([35, 35, 1.2], [0, 0, RADAR_SEAT+.6]), *holes])


def check_profile(mesh):
    # Evaluate the actual tessellated surface, including triangle interiors.
    samples = np.vstack((mesh.vertices, mesh.triangles_center))
    r = np.linalg.norm(samples[:, :2], axis=1)
    z = samples[:, 2]
    np.testing.assert_allclose([z.min(), z[r < .01].min()], 0, atol=.001,
                               err_msg="floor and lens tip must touch the bed")
    mask = (r < 18.28) & (z < LENS_EDGE)
    r, h = r[mask], LENS_EDGE-z[mask]
    if len(h) < 1000 or r.max() < 17.9 or r.min() > .01:
        raise ValueError("Incomplete outward lens surface")
    target = 9.65*(1-(np.sqrt(1+2.515*(r/18.3)**2)-1)/(np.sqrt(3.515)-1))
    err = np.max(np.abs(h-target))
    assert err < .01, f"Tessellation deviates from fitted profile by {err:.4f} mm"
    # Samples from page 2 of SEN0676 V1.1, traced independently of mesh.
    distances = []
    for radius,rise in [(0,9.65),(4.415,8.893),(7.797,7.379),(11.179,5.298),
                        (14.561,2.838),(16.815,1.135),(17.942,.189)]:
        distances.append(np.min(np.hypot(r-radius,h-rise)))
    assert max(distances)<.21, distances
    filled(mesh, cylinder(36.4, LENS_EDGE, LENS_FACE-.001), "solid lens web")
    clear(mesh, cylinder(36.58, LENS_FACE+.001, RADAR_SEAT-.01), "clear aperture to bare board")
    tube = tm.boolean.difference([cylinder(40.16, LENS_FACE-.1, RADAR_SEAT-.01),
                                  cylinder(36.64, LENS_FACE-.2, RADAR_SEAT)])
    filled(mesh, tube, "continuous wall around the radar air gap")
    # The 45° recess flares from Ø36.6 to Ø55.9. Probe both sides of its wall.
    mouth = tm.creation.revolve([[27.92, 0], [18.32, 9.6], [18.32, 0], [27.92, 0]], sections=192)
    clear(mesh, mouth, "open flare around lens")
    ramp = tm.creation.revolve([[28, 0], [31.2, 0], [19.6, 11.6], [16.4, 11.6], [28, 0]], sections=192)
    filled(mesh, ramp, "continuous wall from floor to lens")
    land = tm.boolean.difference([cylinder(67.9, 0, 2.39), cylinder(56, -1, 3)])
    filled(mesh, land, "flat bed contact around recess")
    print(f"Outward rise {h.max():.3f}, fitted mesh error {err:.4f}, section samples within {max(distances):.3f} mm")


def check_radar(parts):
    sample = parts["radar-test"]
    bases = [parts[name] for name in ("base", "base-lora", "base-three", "base-lora-three", "rail-base")]
    board = radar_pcb()
    seat = RADAR_SEAT
    for part in [sample, *bases]:
        check_profile(part)
        for sign in (-1, 1):
            x = sign * 11.875
            filled(part, box([2.65, 1.9, 26], [x, sign*19.1, 21.5]), "continuous clip stem")
            clear(part, box([2.75, .7, 23], [x, sign*17.7, 23]), "clip clear of tube")
            clear(part, box([2.75, 1.6, 26], [x, sign*20.95, 26]), "clip release space")
            blocked(part, box([2.7, .7, .8], [x, sign*17.1, seat+1.95]), "PCB catch")
        clear(part, board, "seated bare radar board")
        for x, y in corners(15.5, 15.5):
            filled(part, box([2.8, 2.8, .5], [x, y, seat-.25]), "radar corner support")
        clear(part, box([35.4, 32, 20], [0, 0, seat+11.6]), "open side guides")
        clear(part, box([27, 35.4, 14], [0, 0, seat+12.6]), "clear insertion above catches")
    # The only interference during straight insertion may be the snap noses.
    sweep = box([35.2, 35.2, LID_TOP-seat], [0, 0, (LID_TOP+seat)/2])
    noses = [box([2.85, 2, 4], [s*11.875, s*17.5, seat+3.4]) for s in (-1, 1)]
    insertion = tm.boolean.difference([sweep, *noses])
    region = cylinder(67, -1, 40)
    sample_volume = overlap(sample, region)
    for base in bases:
        check_floor(base)
        clear(base, insertion, "board insertion")
        filled(base, sample, "test piece in shell")
        np.testing.assert_allclose(overlap(base, region), sample_volume,
                                   rtol=0, atol=.01, err_msg="test voids")
    print("Passed integral lens, continuous cavity wall, bare board, clip engagement and solid floor checks.")


def check_main_pcb(parts, lid):
    # Sweep the full board envelope from the open rim down to the seats.
    sweep = pcb_gauge(top=LID_TOP)
    clear(lid, pcb_gauge(), "PCB")
    pack = box([61.5, 72, 27.5], [0, -17.2, 62.05])  # tape + pack + 5 mm
    clear(lid, pack, "pack + headroom")
    # 2.5 mm lead envelope with 4 mm radius exclusions at the four seats.
    lands = [cylinder(8, 43, 48, x, y) for x, y in PCB_MOUNTS.values()]
    leads = pcb_gauge(top=49.2).apply_translation([0, 0, -2.5])
    leads = tm.boolean.difference([leads, *lands])
    for name in ("base", "base-lora", "rail-base"):
        case = parts[name]
        clear(case, sweep, f"{name} PCB insertion")
        clear(case, pack, f"{name} pack + headroom")
        clear(case, leads, f"{name} underside leads")
        for ref, (x, y) in PCB_MOUNTS.items():
            label = f"{name} {ref}"
            clear(case, cylinder(2.62, 36.8, 48, x, y), f"{label} pilot")
            filled(case, cylinder(6.8, 36.4, 36.6, x, y), f"{label} pilot bottom")
            face = cylinder(6.9, 46.6, 46.7, x, y)
            core = cylinder(3.8, 46, 47, x, y)
            filled(case, tm.boolean.difference([face, core]), f"{label} seat")
    print("Passed B14/B16 insertion and H1–H4 checks on all three bases.")


def check(parts):
    lid = installed_lid(parts["lid"])
    check_logo(parts,lid)
    check_seal(parts,lid)
    check_main_pcb(parts, lid)
    check_radar(parts)
    check_service(parts, lid)
    check_entries(parts,lid)
    check_antenna(parts,lid)
    check_tracks(parts)
    for name in PLATES:
        check_plate(parts, name)
    for angle in BEAMS:
        check_panel(parts, lid, angle)
    for name in ("bracket", "metal-bracket"):
        check_rail_mount(parts, lid, name)
    print("Passed lid, seats, PCB, leads, three-cell reserve and radar fit checks.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="verify the existing STLs")
    args = parser.parse_args()
    if args.check_only:
        lid_inserts(STL / "tall")
        check(load())
        return
    with tempfile.TemporaryDirectory() as tmp:
        for part in SIZES:
            dest = stl_path(Path(tmp), part)
            dest.parent.mkdir(exist_ok=True)
            subprocess.run([os.getenv("OPENSCAD", "openscad"), "--hardwarnings",
                            "-o", str(dest), "-D", f'part="{part}"',
                            str(ROOT / "src/sensor_box.scad")], check=True)
        parts = load(Path(tmp))
        check(parts)
        for name, mesh in parts.items():
            dest = stl_path(STL, name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            mesh.export(dest)
        lid_inserts(STL / "tall", copy=True)
        check(load())


if __name__ == "__main__":
    main()
