"""Pack the three checked STLs onto separate H2S plates. No printer connection."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'sensor/scripts'))
import h2s
import h2s_plates

NAME = 'bit-adapter-H2S'
PLATES = {'01 Fit test': 'fit-test', '02 Compact': 'compact', '03 Slim reach': 'slim'}


def build(work):
    install = subprocess.check_output(['flatpak', 'info', '--show-location', h2s.APP], text=True)
    profiles = Path(install.strip()) / 'files/share/BambuStudio/profiles/BBL'
    machine, filament, process = h2s.settings(profiles, 'compact-shoe')
    process.update(name='Bit adapter ASA 0.20 @BBL H2S', top_shell_layers='90',
                   wall_loops='10', brim_object_gap='0.1',
                   outer_wall_speed=['30'] * 3, inner_wall_speed=['50'] * 3)
    for preset in (machine, filament, process):
        (work / (preset['type']+'.json')).write_text(json.dumps(preset))
    groups = {}
    for plate, stem in PLATES.items():
        stl = HERE / (stem+'.stl')
        mesh = h2s.on_bed(stl)
        mesh.export(work / stl.name)
        groups[plate] = [(stl, mesh)]
    project = work / (NAME+'.3mf')
    subprocess.run(h2s.studio_command(work) + [
        '--load-settings', f'{work}/machine.json;{work}/process.json',
        '--load-filaments', str(work/'filament.json'), '--export-3mf', project.name,
        *[str(work/(stem+'.stl')) for stem in PLATES.values()]], cwd=work, check=True)
    h2s_plates.prepare(project, groups)
    with ZipFile(project) as package:
        assert package.testzip() is None
        cfg = json.loads(package.read('Metadata/project_settings.config'))
        assert cfg['printer_settings_id'] == h2s.MACHINE
        assert cfg['filament_type'] == ['ASA'] and cfg['curr_bed_type'] == h2s.PLATE
        for key in ('layer_height','wall_loops','sparse_infill_density','enable_support'):
            assert cfg[key] == process[key], key
    h2s.slice_project(work, NAME)
    result = json.loads((work/'result.json').read_text())
    assert result['return_code'] == 0, result['error_string']
    for i, (label, plate) in enumerate(zip(groups, result['sliced_plates'], strict=True), 1):
        assert plate['id'] == i and plate['filament_change_times'] == 0
        assert 'Sparse infill' not in plate['feature_type_times']
        print(h2s.plate_estimate(plate, label, [PLATES[label]+'.stl']))
    shutil.copyfile(project, HERE/project.name)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        build(Path(tmp))
