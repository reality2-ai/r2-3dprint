"""Check nominal mating shapes and the MarikoNode lid screw approaches in millimetres."""
from pathlib import Path

import manifold3d as md
import numpy as np
import trimesh as tm

HERE = Path(__file__).resolve().parent
DRIVE_AF = 6.35  # nominal 1/4 inch socket
FLAT_RADIUS = (DRIVE_AF - 0.10) / 2
# See sensor/src/seal.scad. Z 60.8 seat, 3 mm cap, 1.5 mm socket.
TIP = 60.8 - 3 + 1.5
SCREWS = [(57,0),(-57,0),(0,81.5),(0,-81.5)] + [
    (sx*54.25, sy*76.25) for sx in (-1, 1) for sy in (-1, 1)]


def solid(path):
    mesh = tm.load_mesh(path)
    assert mesh.is_volume and mesh.body_count == 1 and mesh.is_watertight
    m = md.Manifold(md.Mesh64(np.ascontiguousarray(mesh.vertices),
                              np.ascontiguousarray(mesh.faces, dtype=np.uint64)))
    assert m.volume() > 0
    return m


def hexagon(af, z0, z1):
    return md.Manifold.cylinder(z1-z0, af/np.sqrt(3), quality=6).rotate((0,0,30)).translate((0,0,z0))


def section_radii(part, z, inside):
    # Measure face centres on the uncompressed print. The three raised
    # lands are intended to bed in, so gauge their interference separately.
    values = []
    for angle in np.arange(6)*np.pi/3:
        ray = part.ray_cast((0,0,z), (9*np.cos(angle),9*np.sin(angle),z))
        assert len(ray) == (2 if inside else 1)
        values.append(9*ray[0].distance)
    return values


def check(name, height, shaft, depth):
    m = solid(HERE / (name+'.stl'))
    np.testing.assert_allclose(m.bounding_box(),[-5.8,-5.8,0,5.8,5.8,height],atol=.002)
    np.testing.assert_allclose(section_radii(m,1,False),FLAT_RADIUS,atol=.002)
    np.testing.assert_allclose(section_radii(m,4,False),[FLAT_RADIUS+.09,FLAT_RADIUS]*3,atol=.006)
    np.testing.assert_allclose(section_radii(m,height-3,True),[1.96,2.1]*3,atol=.006)
    np.testing.assert_allclose(section_radii(m,height-.8,True),2.1,atol=.002)
    # Only the friction lands should touch the male and female gauges.
    drive = m ^ md.Manifold.cylinder(shaft-.01, 8)
    for hit,lo,hi in ((drive-hexagon(DRIVE_AF,-1,shaft), 1.8,7.2),
                      (m^hexagon(4,height-depth+.01,height+1), height-5.4,height-1.2)):
        assert len(hit.decompose()) == 3
        assert hit.bounding_box()[2] > lo and hit.bounding_box()[5] < hi
    assert (m^hexagon(4,height-depth-.2,height-depth-.01)).volume() > 2.5
    print(name, 'passed shaft, socket, friction land and stop checks')
    return m


def access(slim):
    # The 28 mm bit protrudes 15 mm. Use the full 4 mm hex envelope
    # all the way to the screw tip. Only the approach through the base is tested.
    end = TIP - (28-13)
    tool = slim.translate((0,0,end-75.6)) + hexagon(4,end,TIP)
    # Round gauge checks the swept volume with 0.1 mm extra radial clearance.
    sweep = md.Manifold.cylinder(TIP,3.25,quality=96)
    for name in ('base-b14','base','base-four'):
        case = solid(HERE.parent / 'sensor/stl/case' / (name+'.stl'))
        for x,y in SCREWS:
            for gauge in (tool, sweep):
                assert (case ^ gauge.translate((x,y,0))).is_empty(), (name,x,y)
        print(name, 'passed all eight lid approaches')


if __name__ == '__main__':
    check('fit-test',19.6,9,6)
    check('compact',35.6,18,13)
    access(check('slim',75.6,18,13))
