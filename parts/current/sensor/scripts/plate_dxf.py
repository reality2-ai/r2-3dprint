"""Write 1:1 mm plate outlines with true circles. Only drilled features are cut."""
from itertools import product
from pathlib import Path

from build import ROOT, PLATES, BRIDGE_HOLES, POD_TAPS, bracket_mesh, clear, cylinder, load
import numpy as np
import trimesh as tm


def write_plate(directory: Path, parts, name):
    # The plate's lower left in the mounted frame is Y=-104, Z=-6.
    plate = bracket_mesh(parts, name)
    rear = PLATES[name]
    np.testing.assert_allclose(plate.bounds, [[rear, -104, -6], [rear+8, 104, 66]])
    holes = [(x,y,4.3,"BRIDGE") for x,y in BRIDGE_HOLES]
    holes += [(x,y,1.25,"POD_M3_TAP_DRILL" if name != "plate" else "A2_M3_TAP_DRILL") for x,y in POD_TAPS]
    if name == "plate":
        holes += [(x,y,2.5,"M6_PILOT") for x,y in product((67,141),(26,54))]
    for x,y,r,_ in holes:
        gauge = cylinder(2*r-.05, rear-1, rear+9)
        gauge.apply_transform(tm.transformations.rotation_matrix(np.pi/2, [0,1,0]))
        clear(plate, gauge.apply_translation([0,x-104,y-6]), "drawing hole")
    filename = "bridge-plate.dxf" if name == "plate" else "welded-plate.dxf"
    write_blank(directory, filename, 208, 72, holes)


def write_strip(directory: Path):
    # Two per welded clamp trial. The captive strips are 3 mm metal.
    holes = [(14,z,5.5,"M10_CLEARANCE") for z in (12.5,41.5)]
    write_blank(directory, "pressure-strip.dxf", 28, 54, holes)


def write_blank(directory, filename, w, h, holes):
    # AC1015 DXF with $INSUNITS=4 (mm). Keep all annotation off the cut layers.
    records = []
    def record(*pairs):
        records.extend(str(v) for v in pairs)
    record(0,"SECTION",2,"HEADER",9,"$ACADVER",1,"AC1015",9,"$INSUNITS",70,4,0,"ENDSEC")
    record(0,"SECTION",2,"ENTITIES")
    for x,y,u,v in [(0,0,w,0),(w,0,w,h),(w,h,0,h),(0,h,0,0)]:
        record(0,"LINE",100,"AcDbEntity",8,"OUTLINE",100,"AcDbLine",10,x,20,y,30,0,11,u,21,v,31,0)
    for x,y,r,layer in holes:
        record(0,"CIRCLE",100,"AcDbEntity",8,layer,100,"AcDbCircle",10,x,20,y,30,0,40,r)
    record(0,"ENDSEC",0,"EOF")
    directory.mkdir(exist_ok=True)
    (directory/filename).write_bytes(("\r\n".join(records)+"\r\n").encode("ascii"))


if __name__ == "__main__":
    parts = load()
    for name in PLATES:
        write_plate(ROOT / "fabrication", parts, name)
    write_strip(ROOT / 'fabrication')
