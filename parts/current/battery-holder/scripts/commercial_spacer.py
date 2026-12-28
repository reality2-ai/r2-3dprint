"""Build a plain 5 mm commercial-holder spacer and three single-plate projects."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1]
SENSOR = HERE.parent/'sensor'
OUT = HERE.parents[2]/'sensor/battery-spacer'
sys.path[:0] = [str(SENSOR/'scripts'), str(SENSOR/'keyed')]
import h2s
from printer_profiles import BEDS, petg_settings

HEIGHT = 5
NAME = f'Commercial-holder-spacer-{HEIGHT}mm'


def build(work):
    work.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    raw = work/(NAME+'.stl')
    subprocess.run([os.environ.get('OPENSCAD','openscad'), '--hardwarnings',
                    '--export-format','binstl','-o',str(raw),
                    str(HERE/'src/commercial_spacer.scad')], check=True)
    mesh = h2s.tm.load_mesh(raw)
    assert mesh.is_volume and mesh.body_count == 1
    h2s.np.testing.assert_allclose(mesh.extents,[60,34,HEIGHT],atol=.001)
    assert abs(mesh.bounds[0,2]) < .001
    expected = (60*34-(4-h2s.np.pi)*2**2)*HEIGHT
    assert abs(mesh.volume-expected) < .2
    mesh.export(OUT/raw.name)
    loc = subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles = Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    report = dict(dimensions_mm=[60,34,HEIGHT], corner_radius_mm=2, screw_holes='Plain top; mark actual holder holes and drill blind pilots off the board.', printers={})
    for printer,label in [('h2s','H2S'),('a1','A1'),('mini','A1-mini')]:
        folder=work/printer
        folder.mkdir(exist_ok=True)
        name=NAME+'-'+label
        presets=(h2s.settings(profiles,'keyed-standard') if printer=='h2s'
                 else petg_settings(profiles,printer))
        # Solid stock supports later blind pilot holes at the actual screw positions.
        presets[2].update(wall_loops='4',top_shell_layers='40',bottom_shell_layers='5',
                          brim_type='outer_only',brim_width='8',brim_object_gap='0.05',
                          enable_support='0')
        centre=h2s.np.array(BEDS[printer])/2
        placed=mesh.copy().apply_translation([*centre,0])
        models=[(Path(NAME+'.stl'),placed)]
        h2s.export_project(folder,profiles,name,'commercial-spacer',models,presets=presets)
        project=folder/(name+'.3mf')
        h2s.verify_models(project,profiles,'commercial-spacer',models,presets=presets)
        h2s.slice_project(folder,name)
        result=json.loads((folder/'result.json').read_text())
        assert result['return_code']==0
        plate,=result['sliced_plates']
        _,grams,minutes=h2s.plate_estimate(plate,name,[NAME+'.stl'])
        assert not any(kind=='Sparse infill' for _,kind,*_ in h2s.extrusions(folder/'plate_1.gcode',.2,HEIGHT))
        shutil.copyfile(project,OUT/project.name)
        report['printers'][printer]=dict(file=project.name,grams=grams,minutes=minutes,
                                        supports=False,warnings=plate['warning_message'],
                                        solid_toolpaths=True,sha256=hashlib.sha256(project.read_bytes()).hexdigest())
        print(printer,grams,'g',minutes,'min',flush=True)
    report.update(stl_sha256=hashlib.sha256((OUT/raw.name).read_bytes()).hexdigest(),
                  holder_envelope_mm=[75,40,20],
                  nominal_stack_with_one_half_mm_tape_layer=HEIGHT+20+.5,
                  current_case_board_to_lid_mm=27.5,
                  physical_fit='5 mm trial requested on 2026-12-29 after the 7 mm spacer proved too high. Nominal stack is 25.5 mm with a 20 mm loaded holder and one 0.5 mm tape layer, leaving 2 mm under the modelled lid. Physical fit, lower-component clearance, radar-fitting clearance and screw retention remain to be checked.')
    (HERE/'commercial-spacer-validation.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',type=Path,required=True)
    build(parser.parse_args().work.resolve())
