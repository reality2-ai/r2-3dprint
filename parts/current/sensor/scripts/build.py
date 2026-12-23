"""Export and check the shared MarikoNode gaskets and plates. Run from any directory."""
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
# Reference datum for the fit gauges translated by compact.py.
RADAR_SEAT = 34.05
RIM = 87.9
LID_TOP = RIM + 3.2
GROOVE = RIM - 3.2
SIZES = {"gasket": [104, 152, 4], "gasket-closed": [104.457, 152.457, 3.2],
         "welded-plate": [70,210,8], "plate": [70,210,8]}
BEAMS = {15: "beam-15", 25: "beam", 45: "beam-45"}
PLATES = {"welded-plate": -111, "plate": -108}
# Case-side view, measured from the bottom left of the flat plate.
COLUMNS = (-37.5,37.5)
ROWS = (20,50)  # Before the case drop. Lower plate edge at -5.
POD_TAPS = tuple(product((90,120),(15,65)))
BRIDGE_HOLES = tuple(product((15,45,105,165,195),(10,60))) + ((15,35),(195,35))
CENTRES = {name: (-30, 0) for name in PLATES}


def cylinder(diameter, z0, z1, x=0, y=0):
    return tm.creation.cylinder(radius=diameter/2, height=z1-z0, sections=128
                                ).apply_translation([x, y, (z0+z1)/2])


def battery_stem(cells, part):
    """Relative to STL. The two-cell USB pocket stays on the fixed base."""
    if cells == 2 and part == 'base':
        part = 'usb-base'
    return f'../../battery-holder/stl/battery-{cells}-protected-two-part-{part}'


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
    return directory / "shared" / f"{name}.stl"


def lid_inserts(directory, *, copy=False):
    """Keep the printable logo identical to the original Heltec insert."""
    for piece in ("inlay", "root-fit"):
        source = ROOT.parent / "router-heltec/stl" / f"router-heltec-logo-{piece}.stl"
        target = directory / f"logo-{piece}.stl"
        if copy:
            shutil.copyfile(source, target)
        elif target.read_bytes() != source.read_bytes():
            raise ValueError(f"{target} differs from {source}")


def load(directory=STL):
    parts = {}
    for name, size in SIZES.items():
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


def panel_rise(angle):
    """Rise above the 33 mm datum. Allow the 45° frame to pass over the shoes."""
    return 90*sin(radians(angle)) + (8 if angle==45 else 0)


def inclined(m, angle=25):
    m.apply_transform(tm.transformations.rotation_matrix(radians(angle), [0, 1, 0]))
    return m.apply_translation([0, 0, LID_TOP+33+panel_rise(angle)])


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


# WISKA EMT 16 LG. The two J1 pads are at board (13,41.5) and (13,43).
J1 = (-30.5,26.25)
ENTRIES = (J1[1],-17,-47)


def across(d,x0,x1,y,z=59):
    m = tm.creation.cylinder(radius=d/2,height=x1-x0,sections=64).apply_translation([0,0,(x0+x1)/2])
    m.apply_transform(tm.transformations.rotation_matrix(radians(90),[0,1,0]))
    return m.apply_translation([0,y,z])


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


def antenna(radio, land=4):
    # Nominal hardware envelopes. The pigtail routes depend on the connectors.
    x, height = ANTENNAS[radio]
    fitting = tm.boolean.union([coax(6.2,64,88,x), coax(13,75-land,78-land,x), end_axis(hex_prism(13,78,81), x, PORT_Z)])
    tip = tm.creation.revolve([(0,0),(7,0),(7,24),(4.5,height),(0,height)],sections=64)
    pivot = 115 if land == 2.4 else 118  # Flush-seat pair has 37 mm reach.
    tip.apply_translation([x,pivot,PORT_Z])
    elbow = tm.creation.icosphere(radius=7).apply_translation([x,pivot,PORT_Z])
    whip = tm.boolean.union([coax(14,81,95,x), coax(10,94,pivot,x), elbow, tip])
    return fitting, tm.boolean.difference([whip, coax(6.3,80,88.1,x)])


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
                                for y,z in product(COLUMNS, ROWS)])


def stud_mesh():
    # Envelopes in X, turned from the same dimensions as mount.scad.
    section = [(0,-100),(5,-100),(5,-72),(9,-72),(9,-70),(5,-70),
               (5,-62),(8,-62),(8,-60),(5.25,-60),(5.25,-56.7),(0,-56.7)]
    stack = tm.creation.revolve(section, sections=96)
    stack.apply_transform(tm.transformations.rotation_matrix(radians(90), [0, 1, 0]))
    return tm.util.concatenate([stack.copy().apply_translation([0,y,z])
                                for y,z in product(COLUMNS, ROWS)])


def pin(d=6, start=22, end=72):
    shaft = cylinder(d, start, end)
    shaft.apply_transform(tm.transformations.rotation_matrix(radians(-90), [1, 0, 0]))
    return shaft.apply_translation([-82, 0, 10])


def track_sections(parts, hardware=None):
    # Three orthogonal cuts of the same seated upper bolt, at the same scale.
    # Work in the test piece's coordinates. Face all three cuts towards -Y.
    if hardware is None:
        hardware = [welded_bolts()]
    local = [piece.copy().apply_translation([60.5,-COLUMNS[1],0]) for piece in hardware]
    front = box([2,36,36],[.7,0,50])
    axial = box([30,1,36],[-6,0,50])
    plan = box([30,36,1],[-6,0,50])
    for part in (parts["track-test"], *local):
        stop = tm.boolean.intersection([part,front])
        stop.apply_transform(tm.transformations.rotation_matrix(radians(-90), [0,0,1]))
        stop.apply_translation([-40,.7,-50])
        # Centreline through the shank shows the return above the V.
        side = tm.boolean.intersection([part,axial])
        side.apply_translation([6,0,-50])
        slot = tm.boolean.intersection([part,plan])
        slot.apply_transform([[0,1,0,40],[0,0,1,-50],[1,0,0,6],[0,0,0,1]])
        yield tm.util.concatenate([m for m in (stop,side,slot) if not m.is_empty])


def check_bridge_holes(plate,name,studs):
    # Check every option with the case removed for socket access.
    assert len(set(BRIDGE_HOLES))==12
    assert plate.euler_number==2-2*(len(BRIDGE_HOLES)+len(POD_TAPS)+(4 if name=="plate" else 0))
    face = PLATES[name]+8
    for u,v in BRIDGE_HOLES:
        def place(m):
            m.apply_transform(tm.transformations.rotation_matrix(radians(90),[0,1,0]))
            return m.apply_translation([0,u-105,v-5])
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
    return tm.util.concatenate([head.copy().apply_translation([0,u-105,v-5])
                                for u,v in BRIDGE_HOLES])


def radar_pcb():
    holes = [cylinder(2.6, RADAR_SEAT-1, RADAR_SEAT+2, x, y) for x, y in corners(15.5, 15.5)]
    return tm.boolean.difference([box([35, 35, 1.2], [0, 0, RADAR_SEAT+.6]), *holes])


def check(parts):
    for name in PLATES:
        studs = welded_bolts() if name == "welded-plate" else stud_mesh()
        check_bridge_holes(bracket_mesh(parts, name), name, studs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="verify the existing STLs")
    args = parser.parse_args()
    if args.check_only:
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
        check(load())


if __name__ == "__main__":
    main()
