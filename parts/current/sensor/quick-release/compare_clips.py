"""H2S comparison plate for the removable lid clips. No full-kit changes."""
import os
import manifold3d as md
from pathlib import Path
import shutil
import subprocess
import tempfile

from verify import ARCHIVE, HOME, b, build, move, rot, tm, verify
from trial import samples, h2s, hp


def sections(out, fitted):
    """Cut the mid-side station through the actual assembled meshes."""
    fixed, fast = build('B16')
    seal = move(tm.load_mesh(b.STL/'shared/gasket-closed.stl'), 0, 0, 66.6)
    def profile(mesh, label):
        flat = rot(mesh, 90, 0)
        solid = md.Manifold(md.Mesh(flat.vertices.astype('float32'), flat.faces.astype('uint32')))
        section = solid.slice(.03) ^ md.CrossSection.square((29, 22)).translate((43,-77))
        paths = []
        for loop in section.simplify(.001).to_polygons():
            paths.append('M' + ' '.join(f'{x-61:.3f},{76+y:.3f}' for x, y in loop) + 'Z')
        assert paths, label
        return f'<path class="{label}" fill-rule="evenodd" d="{" ".join(paths)}"/>'
    base = ''.join(profile(m, label) for m, label in [
        (fixed['Case'], 'rim'), (fixed['Lid'], 'lid'), (seal, 'seal')])
    html = (out/'section.html.in').read_text()
    for key, clip in [('SMOOTH', fast['Clasp01']), ('RIBBED', move(fitted, 61, 0, 0))]:
        svg = '<svg viewBox="-18 -1 37 23">' + base + profile(clip, 'clip') + '</svg>'
        html = html.replace('__'+key+'__', svg)
    (out/'compare.html').write_text(html)


def main():
    out = HOME / 'clip-test'
    loc = subprocess.check_output(['flatpak', 'info', '--show-location', h2s.APP], text=True)
    profiles = Path(loc.strip()) / 'files/share/BambuStudio/profiles/BBL'
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        folder = Path(tmp)
        source = folder / 'ribbed.stl'
        subprocess.run([os.environ.get('OPENSCAD', 'openscad'), '--hardwarnings',
                        '--export-format', 'binstl', '-o', source, out / 'ribbed.scad'], check=True)
        clip = tm.load_mesh(source)
        assert clip.is_volume and clip.body_count == 1 and abs(clip.bounds[0,2]) < .001
        fitted = rot(move(clip, 0, -67.675, -6), -90, 0)
        for board in ['B14', 'B16']:
            verify(*build(board, fitted), board)
        samples(folder)
        shutil.copyfile(HOME/'stl'/'clasp.stl', folder/'smooth.stl')
        name = 'Lid-clips-H2S'
        hp.PLATES[name] = [(str(folder/stem), x, 160, 0) for stem,x in
                           [('rim',110), ('lid-end',161), ('smooth',204), ('ribbed',241)]]
        hp.build(folder, name, profiles, False)
        paths = list(h2s.extrusions(folder/name/'plate_1.gcode', .2, 12))
        for x in (204, 241):
            walls = {z for z, kind, _, _, u, v in paths if kind == 'Outer wall'
                     and abs(u-x) < 8 and abs(v-160) < 9}
            assert walls == {round(i*.2, 2) for i in range(1, 61)}
        sections(out, fitted)
        shutil.copyfile(source, out / source.name)
        project = name + '.3mf'
        shutil.copyfile(folder/name/project, ARCHIVE/project)


if __name__ == '__main__':
    main()
