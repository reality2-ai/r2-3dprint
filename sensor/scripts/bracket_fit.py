"""Export and gauge the printed stand-in for the compact welded bracket."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np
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


def check(directory):
    pieces = {k: tm.load_mesh(directory / (k + '.stl')) for k in PARTS}
    for name, part in pieces.items():
        if not part.is_volume or part.body_count != 1:
            raise ValueError(name + ' must be one watertight solid')
        np.testing.assert_allclose(part.bounds[0, 2], 0, atol=.001)

    stud = pieces['stud']
    b.clear(stud, c.shift(pieces['check'], 46.4), 'trial socket')
    # Check a turn to release and another full turn at the lead-in.
    for start in (14.6, 41.4):
        for h in np.linspace(start, start + 1.5, 9):
            nut = c.shift(spin(pieces['nut'], (h - .1 - 6.38) / 1.5), h)
            b.clear(stud, nut, 'thread engagement')
        b.blocked(stud, spin(nut, .5), 'thread retention')
    print('Trial socket and matched thread travel passed.')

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
    case = tm.load_mesh(b.ROOT / 'stl' / 'compact.stl')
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
            for obstacle in (plate, mounted(pieces['plate']), strip, pin, case):
                b.clear(obstacle, bolt, 'stud seated')
            b.blocked(case, c.advance(bolt, -.2), 'head contact')
            for gap in (0, clamp.RELEASE):
                h = 14.6 + gap
                nut = spin(pieces['nut'], (h - .1 - 6.38) / 1.5)
                fitted = mounted(spin(nut, .5, (1, 0, 0)), column, row, 54.4 - h)
                for obstacle in (case, pin, c.advance(strip, -gap)):
                    b.clear(obstacle, fitted, 'nut clearance')
            for dz in (0, 5, 15, 30, 45, 65):
                moving = c.advance(case, -clamp.TAKEUP, z=dz)
                b.clear(moving, bolt, 'slide past head')
                b.clear(moving, c.advance(strip, -clamp.RELEASE), 'slide past strip')
    print('Both plates, keyed studs, strips, nuts, pin and case travel passed.')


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
