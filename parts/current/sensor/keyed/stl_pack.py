"""Group the current bed-oriented print meshes for slicers without Bambu profiles."""
from collections import Counter
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

import numpy as np

import all_plates as projects
import check_projects
import plate_plan as plan
from check import HERE, b, tm

sys.path.insert(0,str(HERE.parents[1]))
from print_packs import write_packs

ROOT = HERE.parents[3]/'sensor'
GUIDE = HERE.parent/'print'/'other-printers.md'
TITLES = {
    'ribbed': 'lid clip', 'pin': 'long solar pin',
    'antenna-clip': 'antenna clip', 'cable-clip': 'optional cable guide',
    'gasket-joiner': 'gasket joiner', 'lid': 'outline lid', 'deck': 'carrier',
    'B14': 'B14 shell', 'B16': 'B16 shell', 'P105': 'P105 cradle', 'FIT0600': 'FIT0600 cradle',
}


def add(files, folder, name, mesh, count=1):
    """Re-centre each part independently. Only the position on the bed changes."""
    mesh.apply_translation([0,0,mesh.extents[2]/2] - mesh.bounds.mean(0))
    data = mesh.export(file_type='stl')
    saved = tm.load_mesh(BytesIO(data), file_type='stl')
    assert saved.is_volume and saved.body_count == 1 and abs(saved.bounds[0,2]) < .001, name
    np.testing.assert_allclose(saved.extents, mesh.extents, atol=.0001)
    path = f'{folder}/{count}x {name}.stl'
    assert path not in files
    files[path] = data


def plates(files, tmp):
    labels = plan.H2S
    expected = check_projects.plates(projects.NAMES['h2s']+'.3mf','Bambu Lab H2S','ASA',labels)
    groups = projects.layout(tmp, 'h2s')
    for role, index in plan.numbers(labels).items():
        label = labels[role]
        folder = f'{index:02} - {label}'
        parts = {}
        counts = Counter()
        for file, mesh in groups[label]:
            stem = file.stem.split('-',2)[2]
            if stem in parts:
                previous = parts[stem]
                np.testing.assert_allclose(mesh.vertices-mesh.bounds[0],
                                           previous.vertices-previous.bounds[0], atol=.0001)
            parts[stem] = mesh
            counts[stem+'.stl'] += 1
        assert counts == expected[role], (label, counts)
        for stem, mesh in parts.items():
            add(files, folder, TITLES.get(stem, stem), mesh, counts[stem+'.stl'])


def extras(files):
    add(files,'Extras - upright fit test','relieved upright foot',
        tm.load_mesh(ROOT/'MarikoNode-Upright-fit-test.stl'))
    add(files,'Extras - socket roof test','socket roof test',
        tm.load_mesh(ROOT/'MarikoNode-Socket-roof-test.stl'))
    for name, source in [('RAK cage', 'rak-cage'), ('track gauge', 'fit-tests/track-test')]:
        add(files, 'Extras - RAK and track test', name, tm.load_mesh(b.STL/(source+'.stl')))
    for folder, counts in {
        '01 - Thread trial': {'check':1, 'stud':1, 'nut':2},
        '02 - Hardware': {'clamp-plate':2, 'stud':4, 'nut':8, 'pin':1},
        '03 - One-piece plate': {'plate':1},
        '04 - Split plate': {'centre':1, 'end':2},
    }.items():
        for name, count in counts.items():
            add(files, 'Extras - bench bracket/'+folder, name,
                tm.load_mesh(b.STL/'bracket-fit'/(name+'.stl')), count)


def build():
    files = {'README.md': GUIDE.read_bytes()}
    with TemporaryDirectory() as tmp:
        plates(files, Path(tmp))
    extras(files)
    write_packs(ROOT,'MarikoNode',files)


if __name__ == '__main__':
    build()
