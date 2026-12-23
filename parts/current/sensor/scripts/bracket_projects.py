"""Rebuild the printed bracket kits, RAK cages and track gauges."""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

import trimesh as tm

import bracket_fit as fit
import build as b
import h2s


def layout(mini):
    # Every threaded part stays upright. Stagger the three columns of
    # hexagons on the mini to leave space for the wider pressure strips.
    if mini:
        yield 'centre', 0, -47
        for x in (-72, -40.75):
            yield 'end', x, 29
        for x in (-9.5, 21.75):
            yield 'clamp-plate', x, 29
        yield 'pin', 0, 77
        for x, y in ((47, 0), (63, 9), (79, 0)):
            for i in range(4):
                yield 'stud' if x == 47 else 'nut', x, y + 18*i
    else:
        yield 'plate', 0, -82
        for x in (-88, -43):
            yield 'clamp-plate', x, 24
        yield 'pin', 0, 112
        for y in (-1, 37, 75):
            for x in (0, 38, 76, 114):
                yield 'stud' if y == -1 else 'nut', x, y


def kit(mini, trial=False):
    pieces = []
    coupon = [('check',-35,0), ('stud',5,0), ('nut',40,18), ('nut',40,-18)]
    for name, x, y in coupon if trial else layout(mini):
        part = tm.load_mesh(fit.OUTPUT / (name + '.stl'))
        cx, cy, _ = part.bounds.mean(0)
        part.apply_translation([x-cx, y-cy, 0])
        for other in pieces:
            b.clear(part, other, 'print layout')
        pieces.append(part)
    return tm.util.concatenate(pieces)


def presets(profiles, printer, name, threaded):
    if printer == 'h2s':
        machine, filament, process = h2s.settings(profiles, name)
        if threaded:
            process.update(name='Mariko Bracket 0.15 @BBL H2S', layer_height='0.15', brim_width='5')
    else:
        model, profile = ('A1 mini','A1M') if printer == 'mini' else ('A1','A1')
        machine = h2s.preset(profiles / 'machine', f'Bambu Lab {model} 0.4 nozzle')
        machine['curr_bed_type'] = h2s.PLATE
        filament = h2s.preset(profiles / 'filament', f'Generic PETG @BBL {profile}')
        process = h2s.preset(profiles / 'process', f'0.20mm Standard @BBL {profile}')
        process.update(curr_bed_type=h2s.PLATE, wall_loops='4', enable_support='0',
                       top_shell_layers='60', brim_type='outer_only', brim_width='3',
                       bridge_no_support='1', detect_narrow_internal_solid_infill='0',
                       support_interface_pattern='rectilinear', support_type='normal(manual)')
        if threaded:
            process.update(layer_height='0.15', top_shell_layers='6', bottom_shell_layers='6',
                           sparse_infill_pattern='gyroid', sparse_infill_density='20%',
                           brim_type='no_brim', brim_width='0', outer_wall_speed=['80'],
                           top_shell_thickness='0.9')
    return machine, filament, process


CENTRES = {'mini': (90,90), 'a1': (128,128), 'h2s': (170,160)}


def rebuild(printers=CENTRES):
    loc = subprocess.check_output(['flatpak', 'info', '--show-location', h2s.APP], text=True)
    profiles = Path(loc.strip()) / 'files/share/BambuStudio/profiles/BBL'
    for printer in printers:
        mini = printer == 'mini'
        folder = Path() if mini else Path(printer)
        bed = CENTRES[printer]
        jobs = [('rak-cage', 'rak-cage.stl'),
                             ('compact-track-test', 'fit-tests/track-test.stl'),
                             ('kit' if mini else 'bracket-16', None)]
        if printer == 'a1':
            jobs.append(('thread-trial', None))
        for name, source in jobs:
            dest = b.ROOT / 'print'
            if source is None:
                dest /= 'bracket-fit'
            mesh = kit(mini, name == 'thread-trial') if source is None else tm.load_mesh(b.STL / source)
            mesh.apply_translation([*bed, mesh.extents[2]/2] - mesh.bounds.mean(0))
            assert (mesh.bounds[0, :2] > 1).all()
            models = [(Path(name + '.stl'), mesh)]
            settings = presets(profiles, printer, name, source is None)
            with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp:
                work = Path(tmp)
                h2s.export_project(work, profiles, name, name, models, presets=settings)
                project = work / (name + '.3mf')
                h2s.slice_project(work, name)
                print(h2s.inspect_slice(work, name, centre=bed), flush=True)
                (dest / folder).mkdir(parents=True, exist_ok=True)
                shutil.copyfile(project, dest / folder / project.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--printer', choices=CENTRES)
    args = parser.parse_args()
    rebuild([args.printer] if args.printer else CENTRES)
    fit.check_projects({k: tm.load_mesh(fit.OUTPUT / (k + '.stl')) for k in fit.PARTS})
