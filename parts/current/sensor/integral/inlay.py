"""Print the common insert and a matching section of the upright front wall."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from verify import ARCHIVE, HOME, load, tm, b
import h2s
import h2s_plates as hp


def check_lugs(gcode, centre=(170,160)):
    # On the second layer each leaf must extend past its grip pad.
    # The first layer provides the lead-in, the final two form the face.
    rows={z:[] for z in [.2,.4,.6,.8,1.,1.2]}
    for z,feature,_,_,x,y in h2s.extrusions(gcode,.2,1.2):
        if feature=='Outer wall' and centre[1]<y<centre[1]+3:
            rows[z].append(x-centre[0])
    for side in (-1,1):
        edge={z:max(side*x for x in xs) for z,xs in rows.items()}
        assert edge[.4]>edge[.6]+.06 and edge[.6]>edge[.2]+.1
        assert edge[.8]>max(edge[1.],edge[1.2])+.04


def build(work):
    name='Integral-front-inlay-H2S'
    profiles=Path(subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True).strip())/'files/share/BambuStudio/profiles/BBL'
    # Keep a strip of the real floor so the trial stands on the same face.
    sample=tm.boolean.intersection([load('B16'),b.box([18,50,52],[48,0,26])])
    assert sample.is_volume and sample.body_count==1
    sample.export(HOME/'stl/front-wall-test.stl')
    plates={}
    for key,stem in [('1 - Tree','front-inlay'),('2 - Optional fit test','front-wall-test')]:
        path=HOME/'stl'/(stem+'.stl')
        plates[key]=[(path,h2s.on_bed(path))]
    models=[pair for group in plates.values() for pair in group]
    profile='logo-inlay'
    project=work/(name+'.3mf')
    h2s.export_project(work,profiles,name,profile,models)
    hp.prepare(project,plates)
    for i,(_,mesh) in enumerate(models):
        mesh.apply_translation(hp.origin(i))
    h2s.verify_models(project,profiles,profile,models)
    h2s.slice_project(work,name)
    result=json.loads((work/'result.json').read_text())
    assert result['return_code']==0,result['error_string']
    for i,((path,_),plate) in enumerate(zip(models,result['sliced_plates'],strict=True),1):
        assert plate['id']==i and plate['filament_change_times']==0
        print(h2s.plate_estimate(plate,path.stem,[path.name]))
    check_lugs(work/'plate_1.gcode')
    shutil.copyfile(project,ARCHIVE/project.name)


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        build(Path(tmp))
