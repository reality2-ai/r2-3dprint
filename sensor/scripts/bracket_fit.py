"""Export and gauge the printed stand-in for the compact welded bracket."""
import argparse
from collections import Counter
import os
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
from scipy.spatial import cKDTree
import trimesh as tm

import build as b
import clamp
import compact as c

PARTS = ('centre', 'end', 'plate', 'stud', 'nut', 'strip', 'check', 'pin')
OUTPUT = b.ROOT / 'stl' / 'bracket-fit'


def render(directory):
    for name in PARTS:
        dest = directory / (name + '.stl')
        subprocess.run([os.getenv('OPENSCAD', 'openscad'), '--hardwarnings',
                        '-D', f'part="{name}"', '-o', dest,
                        b.ROOT / 'src' / 'bracket_fit.scad'], check=True)
        mesh = tm.load_mesh(dest)
        mesh.apply_translation([0, 0, -mesh.bounds[0, 2]])
        mesh.export(dest)


def spin(mesh, turns, axis=(0, 0, 1)):
    return mesh.copy().apply_transform(tm.transformations.rotation_matrix(
        2 * np.pi * turns, axis))


def fitted_nut(mesh, h):
    # Match the thread phase at distance h from the top of the head.
    return spin(mesh, (h - .1 - 6.38) / 1.5)


def preview_parts():
    """The 14 kit meshes in plate coordinates, with the nuts seated."""
    parts = {k: tm.load_mesh(OUTPUT / (k + '.stl')) for k in PARTS}
    yield 'Plate_Centre', parts['centre'], '236d68'
    for side, x in enumerate((-37, 37)):
        end = spin(parts['end'], .5 if not side else 0)
        yield f'Ends_{side}', c.advance(end, 89.5 if side else -89.5), '4f9e91'
        yield f'Strips_{side}', c.advance(parts['strip'], x, 4.5, 39.8), '497ca9'
        for i, y in enumerate((19, -10)):
            index = 2 * side + i
            stud = spin(parts['stud'], .5, (1, 0, 0))
            nut = spin(fitted_nut(parts['nut'], 14.6), .5, (1, 0, 0))
            yield f'Studs_{index}', c.advance(stud, x, y, 54.4), 'a6b6c3'
            yield f'Nuts_{index}', c.advance(nut, x, y, 39.8), 'e5a02e'
    flat = spin(parts['pin'], .5, (0, 1, 0))
    yield 'Pin_Keeper', c.advance(spin(flat, .25, (1, 0, 0)), -4, -20.8, 29.8), 'c47b36'


def socket_section():
    """Cut the printed trial pair along the bolt axis, centred on the ridge."""
    sample = tm.load_mesh(OUTPUT / 'check.stl')
    bolt = c.shift(spin(tm.load_mesh(OUTPUT / 'stud.stl'), .5, (1, 0, 0)), 54.4)
    window = b.box([16, 8, 14], [0, 4, 5])
    for name, mesh, tint in [('Plate_Socket', sample, '236d68'),
                             ('Studs_Key', bolt, 'a6b6c3')]:
        section = tm.boolean.intersection([mesh, window])
        # Convert plate depth to horizontal and show the cut face towards -Y.
        section.apply_transform([[0, 0, 1, -6], [0, 1, 0, 0],
                                 [-1, 0, 0, 0], [0, 0, 0, 1]])
        yield name, section, tint


def check_projects(pieces):
    """Check the actual Bambu plate meshes, including the internal threads."""
    for name, counts in [('trial', dict(stud=1, nut=1, check=1)),
                         ('kit', dict(centre=1, end=2, stud=4, nut=4, strip=2, pin=1))]:
        with ZipFile(b.ROOT / 'print/bracket-fit' / (name + '.3mf')) as project:
            model = ElementTree.fromstring(project.read('3D/Objects/object_1.model'))
        vertices = [[v.attrib[k] for k in 'xyz'] for v in model.iterfind('.//{*}vertex')]
        faces = [[f.attrib[k] for k in ('v1', 'v2', 'v3')]
                 for f in model.iterfind('.//{*}triangle')]
        mesh = tm.Trimesh(np.asarray(vertices, float), np.asarray(faces, int), process=False)
        found = Counter()
        for body in mesh.split(only_watertight=False):
            np.testing.assert_allclose(body.bounds[0, 2], mesh.bounds[0, 2], atol=.001)
            for key in counts:
                source = pieces[key]
                if body.faces.shape != source.faces.shape or not body.is_volume:
                    continue
                # Each copy was translated onto the plate in its STL orientation.
                tree = cKDTree(source.vertices - source.bounds.mean(0))
                errors, indices = tree.query(body.vertices - body.bounds.mean(0))
                if errors.max() < .0001 and len(np.unique(indices)) == len(source.vertices):
                    found[key] += 1
                    break
            else:
                raise ValueError(f'{name}: unrecognised or changed print geometry')
        if found != counts:
            raise ValueError(f'{name}: unexpected part counts {found}')
        print(f'{name}.3mf matches all {sum(found.values())} STL parts.')


def check(directory):
    pieces = {k: tm.load_mesh(directory / (k + '.stl')) for k in PARTS}
    for name, part in pieces.items():
        if not part.is_volume or part.body_count != 1:
            raise ValueError(name + ' must be one watertight solid')
        np.testing.assert_allclose(part.bounds[0, 2], 0, atol=.001)

    if directory == OUTPUT:
        check_projects(pieces)

    stud = pieces['stud']
    # The wider, last-printed face receives the key.
    sample = c.shift(spin(pieces['check'], .5, (1, 0, 0)), 54.4)
    b.clear(stud, sample, 'trial socket')
    # The ridge clears the groove at rest but cannot escape a rigid mouth.
    # This checks geometric capture, not the force needed to flex the arms.
    b.clear(stud, c.shift(sample, .2), 'seated axial clearance')
    for dz in (1, 2, 3, 4):
        contact = tm.boolean.intersection([stud, c.shift(sample, dz)])
        patches = sorted(contact.split(), key=lambda p: p.centroid[0])
        if len(patches) != 2:
            raise ValueError('The ridge should engage only the two flexible walls')
        for side, patch in zip((-1, 1), patches):
            np.testing.assert_allclose(sorted(side * patch.bounds[:, 0]),
                                       [3, 3.3], atol=.001)
    # The raised corners must pass through the nut even before it threads on.
    tip = stud.vertices[stud.vertices[:, 2] > 46.41, :2]
    bore = np.linalg.norm(pieces['nut'].vertices[:, :2], axis=1).min()
    assert np.linalg.norm(tip, axis=1).max() + .4 < bore
    # Check a turn to release and another full turn at the lead-in.
    for start in (14.6, 41.4):
        for h in np.linspace(start, start + 1.5, 9):
            nut = c.shift(fitted_nut(pieces['nut'], h), h)
            b.clear(stud, nut, 'thread engagement')
        b.blocked(stud, spin(nut, .5), 'thread retention')
    print('Trial snap fit, nut passage and matched thread travel passed.')

    # Transform plate coordinates to the case frame, with the case seated.
    def mounted(m, x=0, y=0, z=0):
        return m.copy().apply_transform(np.array([
            [0, 0, 1, z - 111 - clamp.TAKEUP], [1, 0, 0, x],
            [0, 1, 0, y + 25.6], [0, 0, 0, 1]]))

    centre = mounted(pieces['centre'])
    ends = [mounted(spin(pieces['end'], turn), x)
            for turn, x in ((0, 89.5), (.5, -89.5))]
    for end in ends:
        b.clear(centre, end, 'end tabs')
    plate = tm.util.concatenate([centre, *ends])
    np.testing.assert_allclose(plate.bounds, mounted(pieces['plate']).bounds, atol=.001)
    flat = spin(pieces['pin'], .5, (0, 1, 0))
    pin = mounted(spin(flat, .25, (1, 0, 0)), -4, -20.8, 29.8)
    for path in (b.COMPACT_STL / 'compact.stl', b.STL / 'rak-cage.stl'):
        case = tm.load_mesh(path)
        check_holder(case, pieces, mounted, plate, pin)
        print(f'{path.stem}: both plates, keyed studs, strips, nuts, pin and travel passed.')


def check_holder(case, pieces, mounted, plate, pin):
    stud = pieces['stud']
    b.clear(case, pin, 'pin seated')
    for column in (-37, 37):
        strip = mounted(pieces['strip'], column, 4.5, 39.8)
        np.testing.assert_allclose(strip.bounds, c.advance(
            clamp.strip(column), -clamp.TAKEUP).bounds, atol=.001)
        b.clear(case, strip, 'clamped strip')
        b.clear(strip, pin, 'pin past strip')
        b.blocked(case, c.advance(strip, .2), 'pressure contact')
        for row in (-10, 19):
            bolt = mounted(spin(stud, .5, (1, 0, 0)), column, row, 54.4)
            for back in (plate, mounted(pieces['plate'])):
                b.clear(back, bolt, 'ridge seated')
                b.blocked(back, c.advance(bolt, 2), 'ridge retained')
            for obstacle in (strip, pin, case):
                b.clear(obstacle, bolt, 'stud seated')
            b.blocked(case, c.advance(bolt, -.2), 'head contact')
            for gap in (0, clamp.RELEASE):
                h = 14.6 + gap
                nut = fitted_nut(pieces['nut'], h)
                fitted = mounted(spin(nut, .5, (1, 0, 0)), column, row, 54.4 - h)
                for obstacle in (case, pin, c.advance(strip, -gap)):
                    b.clear(obstacle, fitted, 'nut clearance')
            for dz in (0, 5, 15, 30, 45, 65):
                moving = c.advance(case, -clamp.TAKEUP, z=dz)
                b.clear(moving, bolt, 'slide past head')
                b.clear(moving, c.advance(strip, -clamp.RELEASE), 'slide past strip')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true')
    if parser.parse_args().check_only:
        check(OUTPUT)
    else:
        with tempfile.TemporaryDirectory() as folder:
            stage = Path(folder)
            render(stage)
            check(stage)
            OUTPUT.mkdir(exist_ok=True)
            for file in stage.glob('*.stl'):
                (OUTPUT / file.name).write_bytes(file.read_bytes())
