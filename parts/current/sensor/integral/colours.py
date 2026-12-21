"""H2S replacement first plates and a one-change lid, registered as multipart objects."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

from verify import ARCHIVE, HOME, np, tm
import h2s
from colour_lid import GREEN

OUTPUT = ARCHIVE/'colour'
STL = HOME/'stl'
MODEL = '3D/3dmodel.model'
OBJECTS = 'Metadata/model_settings.config'
SETTINGS = 'Metadata/project_settings.config'


def layout(board):
    # Offset each complete object as a unit, preserving the shared coordinate
    # system of its volumes. The case centre is 15 mm right of its bounding box.
    if board:
        yield 'Front '+board, (105,111), [board]
    yield 'Lid', (255,111) if board else (170,160), ['lid-tree','lid-body']
    if board:
        for i,x in enumerate((70,270),1):
            yield f'Shoe {i}', (x,260), ['shoe']


def group(raw, output, groups, board):
    with ZipFile(raw) as src:
        files={n:src.read(n) for n in src.namelist()}
    ET.register_namespace('', 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02')
    ET.register_namespace('p', 'http://schemas.microsoft.com/3dmanufacturing/production/2015/06')
    model=ET.fromstring(files[MODEL])
    model.set('xmlns:BambuStudio','http://schemas.bambulab.com/package/2021')
    resources=model.find('{*}resources')
    build=model.find('{*}build')
    settings=ET.fromstring(files[OBJECTS])
    by_id={o.get('id'):o for o in settings.findall('object')}
    entries=iter(zip(list(resources),list(build),strict=True))
    for label,_,names in groups:
        for i,name in enumerate(names):
            obj,item=next(entries)
            config=by_id[obj.get("id")]
            assert obj.get('id')==config.get('id')==item.get('objectid')
            if not i:
                np.testing.assert_allclose(np.fromstring(item.get('transform'),sep=' ').reshape(4,3),
                                           np.eye(4,3),atol=.0001)
            part=config.find('part')
            extruder=config.find("metadata[@key='extruder']")
            assert int(extruder.get('value'))==(1 if name.endswith('-tree') else 2)
            part.insert(1,extruder)
            if i==0:
                parent,meta=obj,config
                meta.find("metadata[@key='name']").set('value',label)
                if label.startswith('Front'):
                    for k,v in [('bridge_angle','0'),('top_shell_layers','90')]:
                        meta.insert(2,ET.Element('metadata',key=k,value=v))
            else:
                parent.find('{*}components').append(obj.find('.//{*}component'))
                meta.append(part)
                resources.remove(obj)
                build.remove(item)
                settings.remove(config)
        meta.find('metadata[@face_count]').set('face_count',str(sum(
            int(e.get('face_count')) for e in meta.iter('mesh_stat'))))
    assert next(entries,None) is None
    files[MODEL]=ET.tostring(model,encoding='utf-8',xml_declaration=True)
    files[OBJECTS]=ET.tostring(settings,encoding='utf-8',xml_declaration=True)
    config=json.loads(files[SETTINGS])
    config['first_layer_print_sequence']=['1','2']
    if board:
        config.update(wipe_tower_x=['140'],wipe_tower_y=['229'])
    files[SETTINGS]=json.dumps(config,indent=4).encode()
    with ZipFile(output,'w',ZIP_DEFLATED) as z:
        for path,blob in files.items():
            z.writestr(path,blob)


def check_project(project, groups):
    """Check each volume against its registered CAD mesh, including the first-layer lid tree."""
    from scipy.spatial import cKDTree

    with ZipFile(project) as src:
        config=json.loads(src.read(SETTINGS))
        assert config['printer_settings_id']==h2s.MACHINE and config['enable_support']=='0'
        assert config['filament_type']==['ASA','ASA'] and config['nozzle_diameter']==['0.4']
        data=ET.fromstring(src.read(MODEL))
        objects={obj.get('id'):obj for obj in ET.fromstring(src.read(OBJECTS)).findall('object')}
        items=data.findall('.//{*}item')
        assert len(objects)==len(groups)
        for (label,xy,names),item in zip(groups,items,strict=True):
            obj=objects[item.get('objectid')]
            assert item.get('printable')=='1' and obj.find("metadata[@key='name']").get('value')==label
            components=data.findall(".//{*}object[@id='%s']/{*}components/{*}component"%obj.get('id'))
            for name,part,component in zip(names,obj.findall('part'),components,strict=True):
                assert part.get('id')==component.get('objectid')
                spool=part.find("metadata[@key='extruder']").get('value')
                assert spool==('1' if name.endswith('-tree') else '2')
                path=next(v for k,v in component.attrib.items() if k.endswith('}path'))
                mesh=ET.fromstring(src.read(path.lstrip('/')))
                points=np.array([[float(p.get(k)) for k in 'xyz'] for p in mesh.iterfind('.//{*}vertex')])
                for node in (component,item):
                    matrix=np.fromstring(node.get('transform'),sep=' ').reshape(4,3)
                    points=points@matrix[:3]+matrix[3]
                expected=position(name,*xy)
                assert len(points)==len(expected.vertices)
                assert cKDTree(points).query(expected.vertices)[0].max()<.001, name


def position(stem,x,y):
    part=tm.load_mesh(STL/(stem+'.stl'))
    if stem=='shoe':
        return part.apply_translation([x,y,part.extents[2]/2]-part.bounds.mean(axis=0))
    return part.apply_translation([x,y,0])


def make(work,board):
    name='Integral-'+(board+'-' if board else '')+'lid-H2S'
    work=work/name
    work.mkdir(parents=True,exist_ok=True)
    project=work/(name+'.3mf')
    profiles=Path(subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True).strip())/'files/share/BambuStudio/profiles/BBL'
    machine,white,process=h2s.settings(profiles,'compact-lid')
    green=dict(white,filament_colour=[GREEN])
    for key,data in dict(machine=machine,process=process,green=green,white=white).items():
        (work/(key+'.json')).write_text(json.dumps(data))
    groups=list(layout(board))
    paths=[]
    ids=[]
    for label,(x,y),names in groups:
        for stem in names:
            part=position(stem,x,y)
            paths.append(work/f'{len(paths)+1:02}-{stem}.stl')
            part.export(paths[-1])
            ids.append('1' if stem.endswith('-tree') else '2')
    cmd=h2s.studio_command(work)
    subprocess.run(cmd+['--load-settings',f'{work}/machine.json;{work}/process.json',
        '--load-filaments',f'{work}/green.json;{work}/white.json',
        '--load-filament-ids',','.join(ids),'--export-3mf','raw.3mf',*paths],cwd=work,check=True)
    group(work/'raw.3mf',project,groups,board)
    check_project(project,groups)
    h2s.slice_project(work,name)
    result=json.loads((work/'result.json').read_text())
    assert result['return_code']==0,result['error_string']
    plate,=result['sliced_plates']
    print(name,plate['warning_message'],len(plate['objects']),plate['filament_change_times'],
          round(plate['total_predication']/60),[round(f['total_used_g'],1) for f in plate['filaments']],flush=True)
    assert len(plate['objects'])==len(groups) and not plate['warning_message']
    assert not any('Support' in k for k in plate['feature_type_times'])
    assert plate['filament_change_times']==1
    if board:
        h2s.check_stop_paths(work/'plate_1.gcode',(90,111))
    OUTPUT.mkdir(exist_ok=True)
    shutil.copyfile(project,OUTPUT/project.name)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('board',choices=['B14','B16','lid'])
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        make(Path(tmp),None if args.board=='lid' else args.board)
