"""Voltaic P105 R9C panel and slide-in frame. Coordinates in mm on the beam tops."""
from itertools import product
from pathlib import Path
import os
import subprocess
import tempfile

import numpy as np
import trimesh as tm

import build as b

# Compact case. The 6 mm shoe shelf clears the 73 mm lid by 3 mm.
CABLE_OD = 3.2  # mm, P105 STEP solid 14
DECK_Z = 73 + 3 + 6
SUPPORT_Z = DECK_Z + 12
PANEL_DATUM = SUPPORT_Z + 33
CENTRE = np.array([18.,0.])
HOLES = [CENTRE+xy for xy in [*product((-103.6,103.6),(-66.6,66.6)),
                               (0,-67.6),(0,67.6)]]


def printed(name):
    return tm.load_mesh(b.STL/'solar'/f'p105-{name}.stl')


def adapter():
    m=printed('frame')
    m.apply_transform(np.diag([1,-1,-1,1]))
    return m.apply_translation([0,0,14])


def rail(side):
    # Undo the diagonal, outside-face-down print pose. The second rail is
    # the first turned 180 degrees about the panel centre, not mirrored.
    m=printed('rail')
    m.apply_transform(tm.transformations.rotation_matrix(-np.pi/4,[0,0,1]))
    m.apply_translation([0,0,-91.5])
    m.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    m.apply_translation([0,0,23.8])
    m.apply_transform(np.diag([side,side,1,1]))
    return m.apply_translation([*CENTRE,0])


def transform(angle,heading,*,lift=0):
    # Change the tilt axis without swinging the long edge across the bridge.
    a=np.radians(angle)
    t=tm.transformations.rotation_matrix(np.radians(heading),[0,0,1])
    mat=t @ tm.transformations.rotation_matrix(a,[0,1,0]) @ t.T
    mat[2,3]=PANEL_DATUM+b.panel_rise(angle)+lift
    return mat


def fit(part,angle,heading=0,*,lift=0):
    return part.copy().apply_transform(transform(angle,heading,lift=lift))


def rounded(width,height,r,z0,z1):
    points=[[x+r*np.cos(t),y+r*np.sin(t),z] for x,y,z in
            product((r-width/2,width/2-r),(r-height/2,height/2-r),(z0,z1))
            for t in np.linspace(0,2*np.pi,33)]
    return tm.convex.convex_hull(np.array(points))


def rim():
    # Nominal finished dimensions, including laminate. Ø3 EVA at the face.
    blank=rounded(223,148,12.7,22,25.6).apply_translation([*CENTRE,0])
    cuts=[b.cylinder(3,21,27,*p) for p in HOLES]
    cuts.extend(b.cylinder(4,21,24,*p) for p in HOLES)
    return tm.boolean.difference([blank,*cuts])


REFERENCE = b.ROOT/'view/Voltaic-P105-R7.glb'


def export_reference(board,cells,jbox):
    np.testing.assert_allclose(board.extents,[221,146,2],atol=.005)
    for xy in HOLES:
        b.clear(board,b.cylinder(3.94,21,25,*xy),'P105 STEP alignment')
    ref=tm.Scene()
    for name,mesh in [('Board',board),('Cells',cells),('Junction',jbox)]:
        ref.add_geometry(mesh.apply_scale(.001),node_name=name,geom_name=name)
    ref.export(REFERENCE,include_normals=False)


def display_parts():
    source=tm.load_scene(REFERENCE).geometry
    # Display the R7 cells at the surface of the 3.6 mm datasheet envelope.
    top=tm.boolean.intersection([rim(),b.box([230,160,1.6],[18,0,24.8])])
    yield 'Board',source['Board'].apply_scale(1000),'202934'
    yield 'Skin',top,'263042'
    yield 'Cells',source['Cells'].apply_scale(1000).apply_translation([0,0,1.6]),'294866'
    yield 'Junction',source['Junction'].apply_scale(1000),'42494b'
    yield 'Adapter',adapter(),'428486'
    yield 'RailRF',rail(1),'28515d'
    yield 'RailM8',rail(-1),'28515d'
    yield 'Bolts',fasteners(),'d1d8de'


def junction():
    return b.box([30,30,5],[53,0,19.5])


def side_pair(profile):
    return tm.util.concatenate([b.end_axis(profile.copy(),18+24*side,10,side) for side in (-1,1)])


def fasteners():
    # Opposite corners give the screwdriver a straight approach past the antennas.
    return side_pair(tm.util.concatenate([b.cylinder(2.6,91.5-16,87),
        b.cylinder(3,87,91.5),b.cylinder(5.5,91.5,94.5)]))


def beam_bolts():
    # Show the tapped portion at pilot diameter for the interference gauges.
    return tm.util.concatenate([item for y in (-70.5,70.5) for item in (
        b.cylinder(2.6,-6.5,6,-18,y),b.cylinder(3,6,9.5,-18,y),
        b.cylinder(5.5,9.5,12.5,-18,y))])


def cable(angle,heading,solar,*,lift=0):
    # Pass over the outer crossbar, with a drip loop at the floor.
    local=[[120,0,-12],[120,0,20],[68,0,20]]
    path=tm.transform_points(local,transform(angle,heading,lift=lift))
    return b.lead([(*solar,0),(*solar,-30),(*solar,-45),(52,57,-45),(128,25,-25),
                   (128,0,34),*path], diameter=CABLE_OD)


def check_plate(plate):
    assert plate.is_volume and plate.body_count==1
    np.testing.assert_allclose(plate.bounds,[[-84,-87,0],[84,87,14]],atol=.001)
    # The unused dovetail ends terminate flush with the track floor.
    # Preserve the entry-side hook ramp beyond the open corners.
    for sx,sy in product((-1,1), repeat=2):
        outer = 80 if sx > 0 else 87
        b.clear(plate,b.box([14,outer-70,6.44],[77*sx,(70+outer)*sy/2,3.22]),
                'no corner teeth')
        b.filled(plate,b.box([5,4,7.5],[80*sx,77*sy,10.25]),'corner floor')
    for sy in (-1,1):
        b.filled(plate,b.box([5,1,1],[80,85*sy,5.8]),'entry rail retaining lip')
    rails=[rail(s) for s in (-1,1)]
    pins=fasteners()
    # The 16 mm release screws engage 11.5 mm, leaving 2 mm at the tip.
    b.clear(plate,side_pair(b.cylinder(2.6,73.51,87)), 'deep side pilots')
    b.filled(plate,side_pair(b.cylinder(2.6,72.5,73.49)), 'blind pilot ends')
    b.filled(plate,side_pair(b.cylinder(2,73.55,76.8)).apply_translation([0,0,-2.5]),
             'web above dovetail')
    skin=rim().apply_translation([0,0,.002])
    vendor=[m for n,m,_ in display_parts() if n in ('Junction','Board','Cells','Skin')]
    # R9C outline +1 mm, datasheet thickness +0.5 mm. Lift just off the seat.
    maximum=rounded(224,149,12.7,22.01,26.11).apply_translation([*CENTRE,0])
    parts=[plate,*rails,pins]
    for i,part in enumerate(parts):
        for other in parts[:i]:
            b.clear(part,other,'P105 frame hardware')
        for panel in (skin,junction(),maximum,*vendor):
            b.clear(part,panel,'P105 panel seating')
    for side,r in zip((-1,1),rails):
        # Constrain each bare rail independently of the panel and lock screw.
        for direction in ([0,0,1], [0,0,-1], [0,1,0], [0,-1,0]):
            step = np.array(direction)
            # Outward travel projects the 45-degree face gap onto Y.
            gap = .25 * (np.sqrt(2) if step[1] == side else 1)
            b.clear(r.copy().apply_translation((gap-.01)*step),plate,'runner clearance')
            b.blocked(r.copy().apply_translation((gap+.01)*step),plate,'runner bearing')
        b.clear(r.copy().apply_translation([0,-.25*side,0]),maximum,'rail seated by side lock')
        b.blocked(skin.copy().apply_translation([0,0,1.3]),r,'panel uplift')
        for dx in (-2.5,2.5):
            b.blocked(skin.copy().apply_translation([dx,0,0]),r,'end return')
        b.blocked(r.copy().apply_translation([1,0,0]),pins,'release screw')
        b.blocked(r.copy().apply_translation([-2,0,0]),plate,'rear stop')
        for distance in (1,5,12,25):
            b.clear(r.copy().apply_translation([0,distance*side,0]),maximum,'edge loading')
        for dx in [1,12,40,90,135,155,200,265]:
            b.clear(r.copy().apply_translation([dx,0,0]),plate,'runner insertion')
    b.clear(plate,b.box([300,31,5.4],[188,0,19.3]),'junction box slide path')
    print('P105 frame, rail insertion, stops, lift capture and release screws passed.')


def build_frame():
    with tempfile.TemporaryDirectory() as folder:
        for name in ('frame','rail'):
            file=Path(folder)/f'p105-{name}.stl'
            subprocess.run([os.getenv('OPENSCAD','openscad'),'--hardwarnings','-D',
                            f'part="p105-{name}"','-o',file,
                            b.ROOT/'src/sensor_box.scad'],check=True)
            mesh=tm.load_mesh(file)
            assert mesh.is_volume and mesh.body_count==1
            assert max(mesh.extents)<180 and abs(mesh.bounds[0,2])<.001
            (b.STL/'solar').mkdir(parents=True, exist_ok=True)
            mesh.export(b.STL/'solar'/file.name)
        sample = Path(folder)/'p105-rail-fit.stl'
        subprocess.run([os.getenv('OPENSCAD','openscad'),'--hardwarnings','--export-format','binstl',
                        '-o',sample,b.ROOT/'test/p105-rail-fit.scad'],check=True)
        gauge = tm.load_mesh(sample)
        assert gauge.is_volume and gauge.body_count == 1 and abs(gauge.bounds[0,2]) < .001
        # Invert the outer-wall-down print pose and compare to the rail at its screw.
        gauge.apply_translation([0,0,-91.5])
        gauge.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
        gauge.apply_translation([42,0,0])
        section = tm.boolean.intersection([rail(1),b.box([32,42,40],[42,77,18])])
        assert gauge.volume + section.volume - 2*b.overlap(gauge,section) < .1
        b.clear(gauge,adapter(),'rail sample seat')
        b.clear(gauge,fasteners(),'rail sample screw')
        (b.STL/'fit-tests').mkdir(parents=True, exist_ok=True)
        (b.STL/'fit-tests'/sample.name).write_bytes(sample.read_bytes())
    check_plate(adapter())


if __name__=='__main__':
    build_frame()
