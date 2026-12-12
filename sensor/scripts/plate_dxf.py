"""Write 1:1 mm plate outlines with true circles. Only drilled features are cut."""
from itertools import product
from pathlib import Path

from build import ROOT, PLATES, bracket_mesh, clear, cylinder, load
import numpy as np
import trimesh as tm


def write_plate(directory: Path, parts, name):
    # The plate's lower left in the mounted frame is Y=-104, Z=-6.
    plate = bracket_mesh(parts, name)
    rear = PLATES[name]
    np.testing.assert_allclose(plate.bounds, [[rear, -104, -6], [rear+8, 104, 66]])
    holes = [(x,y,4.3,"BRIDGE") for x,y in product((14,194),(11,61))]
    if name == "plate":
        holes += [(x,y,2.5,"M6_PILOT") for x,y in product((67,141),(26,54))]
    for x,y,r,_ in holes:
        gauge = cylinder(2*r-.05, rear-1, rear+9)
        gauge.apply_transform(tm.transformations.rotation_matrix(np.pi/2, [0,1,0]))
        clear(plate, gauge.apply_translation([0,x-104,y-6]), "drawing hole")
    # AC1015 DXF with $INSUNITS=4 (mm). Keep all annotation off the cut layers.
    records = []
    def record(*pairs):
        records.extend(str(v) for v in pairs)
    record(0,"SECTION",2,"HEADER",9,"$ACADVER",1,"AC1015",9,"$INSUNITS",70,4,0,"ENDSEC")
    record(0,"SECTION",2,"ENTITIES")
    for x,y,u,v in [(0,0,208,0),(208,0,208,72),(208,72,0,72),(0,72,0,0)]:
        record(0,"LINE",100,"AcDbEntity",8,"OUTLINE",100,"AcDbLine",10,x,20,y,30,0,11,u,21,v,31,0)
    for x,y,r,layer in holes:
        record(0,"CIRCLE",100,"AcDbEntity",8,layer,100,"AcDbCircle",10,x,20,y,30,0,40,r)
    record(0,"ENDSEC",0,"EOF")
    directory.mkdir(exist_ok=True)
    filename = "bridge-plate.dxf" if name == "plate" else "welded-plate.dxf"
    (directory/filename).write_bytes(("\r\n".join(records)+"\r\n").encode("ascii"))


if __name__ == "__main__":
    parts = load(ROOT / "stl")
    for name in PLATES:
        write_plate(ROOT / "fabrication", parts, name)
