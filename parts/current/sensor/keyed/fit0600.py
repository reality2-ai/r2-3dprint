"""Build and check the optional DFRobot rails for the keyed mount."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from check import panel_transform, panel_fit
from check import ARCHIVE, HERE, b, fittings, move, np, parts, p105, read, rot, tm, v
import h2s
import h2s_plates as hp

NAME = 'Keyed-FIT0600-H2S'
STEMS = ['fit0600-rf', 'fit0600-usb']


def export():
    for stem, flag in zip(STEMS, ['true', 'false']):
        path = HERE/'stl'/stem
        subprocess.run([os.getenv('OPENSCAD', 'openscad'), '--hardwarnings',
                        '-D', 'model="fit0600"', '-D', 'rf='+flag,
                        '--export-format', 'binstl', '-o', path.with_suffix('.stl'),
                        HERE/'fit0600.scad'], check=True)
        subprocess.run([sys.executable, HERE.parent/'integral/clean.py', path], check=True)


def plate(folder):
    loc = subprocess.check_output(['flatpak', 'info', '--show-location', h2s.APP], text=True)
    profiles = Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    hp.PLATES[NAME] = [(str(HERE/'stl'/stem), 170, y, 0)
                       for stem, y in zip(STEMS, [115, 205])]
    hp.build(folder, NAME, profiles, False, profile_override='keyed-standard')
    # Probe beside each catch, then inside the open panel channel.
    rows = {}
    for z, kind, x, y, u, w in h2s.extrusions(folder/NAME/'plate_1.gcode', .2, 20):
        if kind != 'Outer wall':
            continue
        for xx, yy in [(177, 115), (129, 205)]:
            if min(x, u) <= xx < max(x, u):
                offset = y + (w-y)*(xx-x)/(u-x) - yy
                if abs(offset) < 16:
                    rows.setdefault((yy, z), []).append(offset)
    for yy in [115, 205]:
        for i in range(1, 18):
            walls = sorted(rows[yy, round(i*.2, 2)])
            assert len(walls) == 6 and min(walls[2]-walls[1], walls[4]-walls[3]) > 1
        assert len(rows[yy, 3.6]) == 4
        _, lower, upper, _ = sorted(rows[yy, 20])
        assert 3 < upper-lower < 3.3  # wall centrelines across the 2.7 mm slot
    shutil.copyfile(folder/NAME/(NAME+'.3mf'), ARCHIVE/(NAME+'.3mf'))


def rails():
    for stem, s in zip(STEMS, [1, -1]):
        mesh = move(rot(move(read(stem), 0, 0, -91.5), 90, 0), 47, 0, 15)
        yield mesh.apply_scale([1, s, 1])


def check_panel(pair):
    sheet = b.box([280, 150, 2], [47, 0, 23.5])
    # Allow for proud ferrules near the corners. Trial dimensions only.
    eyes = [b.cylinder(12, 20, 27, x, y)
            for x in [-85.5, 179.5] for y in [-67.5, 67.5]]
    # Keep the top junction box and cable exit clear at the logo end.
    outlet = b.box([80, 42, 15], [176, 0, 32])
    for rail in pair:
        for part in [sheet, *eyes, outlet]:
            b.clear(part, rail, 'panel')
            for x in [-.98, .98]:
                for y in [-.78, .78]:
                    b.clear(move(part, x, y, 0), rail, 'corner travel')
    for axis, limit in [([1,0,0], 1), ([-1,0,0], 1), ([0,1,0], .8),
                        ([0,-1,0], .8), ([0,0,1], .7), ([0,0,-1], 0)]:
        for delta in [-.02, .02]:
            test = move(sheet, *(np.array(axis)*(limit+delta)))
            assert any(b.overlap(test, rail) > .01 for rail in pair) == (delta > 0)
    return [sheet, *eyes, outlet]


def check():
    pair = list(rails())
    panel = check_panel(pair)
    released = []
    for rail, s in zip(pair, [1, -1]):
        slug = b.box([7.8, 8, 4.1], [18+24*s, s*88.5, 11.55])
        lug = tm.boolean.intersection([rail, slug])
        assert lug.volume > 100
        released.append(tm.util.concatenate([v.without(rail, slug), move(lug, 0, s*2.25, 0)]))

    for board in ['B14', 'B16']:
        ports = list(fittings(board))
        for angle in [15, 25, 45]:
            for heading in [-90, 0, 90]:
                fixed = {name: m for name, m in parts(board, angle, heading).items()
                         if not name.startswith('Rail')}
                fixed.update({f'port{i}': m.copy() for i, m in enumerate(ports)})
                inv = np.linalg.inv(panel_transform(angle, heading))
                for m in fixed.values():
                    m.apply_transform(inv)
                for mesh in [*pair, *panel]:
                    assert panel_fit(mesh, angle, heading).bounds[0,0] > -108
                    for label, m in fixed.items():
                        b.clear(mesh, m, 'installed vs '+label)
                for rail in pair:
                    for sign in [-1, 1]:
                        b.blocked(move(rail, sign, 0, 0), fixed['Frame'], 'catch')
                        b.blocked(move(rail, 0, 0, .55*sign), fixed['Frame'], 'hook')
                for rail in released:
                    for dx in [0, .5, 2, 5, 10, 20, 35, 50, 70, 90, 115, 140, 170, 205]:
                        sliding = move(rail, dx, 0, 0)
                        for label, m in fixed.items():
                            b.clear(sliding, m, f'rail travel {dx} vs {label}')
                print(board, angle, heading, 'passed', flush=True)


if __name__ == '__main__':
    export()
    check()
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        plate(Path(tmp))
