"""Generate the two replacement third plates for an H2S with ASA."""
from pathlib import Path
import shutil
import subprocess
import tempfile

from check import ARCHIVE, HERE
import h2s
import h2s_plates as hp


def layout(cells):
    stl = HERE / 'stl'
    return [
        (str(stl/'upper-frame'), 161, 160, 0),
        (str(stl/'panel-rail'), 170, 30, -45),
        (str(stl/'panel-rail'), 170, 290, -45),
        (str(stl/'keeper'), 40, 133, 0),
        (str(stl/'keeper'), 40, 187, 0),
        *hp.battery_parts(cells, 296, 156),
    ]


def check_paths(gcode):
    """Probe both 3.4 mm leaves and both arms of each side-printed clip."""
    leaves = {30: {}, 290: {}}
    clips = {133: {}, 187: {}}
    for z, kind, x, y, u, w in h2s.extrusions(gcode, .2, 10):
        if kind != 'Outer wall':
            continue
        for xx, centres in [(210, leaves), (36, clips)]:
            if not min(x, u) <= xx < max(x, u):
                continue
            yy = y + (w-y)*(xx-x)/(u-x)
            for centre, rows in centres.items():
                if abs(yy-centre) < 16:
                    rows.setdefault(z, []).append(yy-centre)
    for rows in leaves.values():
        for i in range(1, 18):
            walls = sorted(rows[round(i*.2, 2)])
            # Both print gaps around the leaf remain open.
            assert len(walls) == 6, walls
            assert -6 < walls[2] < -5.3 and -2.5 < walls[3] < -2
            assert min(walls[2]-walls[1], walls[4]-walls[3]) > 1
        assert len(rows[3.6]) == 4
    for rows in clips.values():
        for i in range(1, 51):
            a, b, c, d = sorted(rows[round(i*.2, 2)])
            assert min(b-a, d-c) > 2.5 and c-b > 19


def build(folder):
    loc = subprocess.check_output(['flatpak', 'info', '--show-location', h2s.APP], text=True)
    profiles = Path(loc.strip()) / 'files/share/BambuStudio/profiles/BBL'
    for board, cells in [('B16', 3), ('B14', 2)]:
        name = f'Keyed-{board}-panel-H2S'
        hp.PLATES[name] = layout(cells)
        hp.build(folder, name, profiles, False, profile_override='keyed-standard')
        check_paths(folder/name/'plate_1.gcode')
        shutil.copyfile(folder/name/(name+'.3mf'), ARCHIVE/(name+'.3mf'))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        build(Path(tmp))
