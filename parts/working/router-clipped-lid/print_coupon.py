"""Build/slice an H2S PETG project for the small closure fit trial."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import trimesh

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'current/router-heltec/scripts'))
import projects as router

def main():
    h2s,hp=router.h2s,router.hp
    name='Router-clip-fit-H2S'
    loc=subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles=Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    presets=router.settings(profiles,'h2s')
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as folder:
        work=Path(folder)
        models=[]
        for part,x in [('base-coupon',145),('lid-coupon',170),('clip',195)]:
            mesh=trimesh.load(HERE/'stl'/f'{part}.stl')
            mesh.apply_translation([x-mesh.bounds.mean(0)[0],160-mesh.bounds.mean(0)[1],0])
            models.append((work/f'{part}.stl',mesh))
        h2s.export_project(work,profiles,name,router.PROFILE,models,presets=presets)
        project=work/(name+'.3mf')
        hp.prepare(project,{'Clip grip trial - three separate parts':models},columns=1,
                   settings_for=lambda f:{},bed=router.BEDS['h2s'])
        h2s.verify_models(project,profiles,router.PROFILE,models,presets=presets)
        h2s.slice_project(work,name)
        result=json.loads((work/'result.json').read_text())
        assert result['return_code']==0
        plate,=result['sliced_plates']
        assert not plate['warning_message'],plate['warning_message']
        assert not any('Support' in k for k in plate['feature_type_times'])
        debug=Path.home()/'.cache/router-shared-clip-fit';debug.mkdir(exist_ok=True)
        for file in ('plate_1.gcode','result.json',name+'.3mf'):shutil.copyfile(work/file,debug/file)
        mouth=[(x,y,u,v) for _,kind,x,y,u,v in h2s.extrusions(work/'plate_1.gcode',10.2,10.2)
               if kind=='Overhang wall' and abs(u-x)<.01 and min(y,v)<154 and max(y,v)>166 and 146<x<150]
        bridges=[(x,y,u,v) for _,kind,x,y,u,v in h2s.extrusions(work/'plate_1.gcode',10.6,10.6)
                 if kind=='Bridge' and abs(u-x)<.01 and min(y,v)<153.75 and max(y,v)>166.25 and 142<x<148]
        assert len(mouth)>=4 and len(bridges)>=10, 'Pocket roof must span between both side walls'
        shutil.copyfile(project,HERE/project.name)
        report={'printer':'H2S, PETG, 0.4 mm nozzle, 0.2 mm layers',
                'grams':round(sum(f['total_used_g'] for f in plate['filaments']),1),
                'minutes':round(plate['total_predication']/60),
                'checks':['three correct meshes on the bed','no slice warnings','no generated supports','pocket roof bridges between both side walls'],
                'physical_fit':'pending'}
        (HERE/'coupon-print-validation.json').write_text(json.dumps(report,indent=2)+'\n')
        print(report,flush=True)

if __name__=='__main__':main()
