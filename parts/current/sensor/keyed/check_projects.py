"""Compare plate selections in the two shipped, unsliced Bambu projects."""
from collections import Counter
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[4]


def attr(item, key):
    return item.find(f"metadata[@key='{key}']").get('value')


def check_arched_joints(archive, doc):
    """Reject older flat-roof meshes even if the plate labels still match."""
    model = ET.fromstring(archive.read('3D/3dmodel.model'))
    components = {o.get('id'):o.find('.//{*}component') for o in model.iterfind('.//{*}object')}
    expected = {'P105.stl':2, 'FIT0600.stl':2}
    for obj in doc.findall('object'):
        part = attr(obj,'name').split('-',2)[2]
        if part not in expected:
            continue
        component = components[obj.get('id')]
        path = next(v for k,v in component.attrib.items() if k.endswith('}path'))
        mesh = ET.fromstring(archive.read(path.lstrip('/')))
        vertices = [tuple(float(v.get(axis)) for axis in 'xyz')
                    for v in mesh.iterfind('.//{*}vertex')]
        bed = min(z for x,y,z in vertices)
        # Lugs down. Each crown is 3.7 mm wide and runs 18 mm across
        # the pocket. The 45° slopes close 6.4 mm on either side.
        crown = {(round(x,3),round(y,3)) for x,y,z in vertices if abs(z-bed-20.6)<.001}
        assert crown, f'{part} has no arched joint'
        left = min(x for x,y in crown)
        right = max(x for x,y in crown)
        assert abs(right-left-3.7)<.01, (part,left,right)
        ends = sorted({y for x,y in crown})
        assert len(ends)==2*expected.pop(part), (part,ends)
        assert all(abs(b-a-18)<.01 for a,b in zip(ends[::2],ends[1::2])), (part,ends)
        assert all((x,y) in crown for x in (left,right) for y in ends), part
    assert not expected, expected


def plates(name, printer, material):
    with ZipFile(ROOT / name) as archive:
        assert archive.testzip() is None
        cfg = json.loads(archive.read('Metadata/project_settings.config'))
        assert cfg['printer_model'] == printer
        assert cfg['curr_bed_type'] == 'Textured PEI Plate'
        assert cfg['filament_type'] == [material]
        assert cfg['nozzle_diameter'] == ['0.4'] and cfg['enable_support'] == '0'
        doc = ET.fromstring(archive.read('Metadata/model_settings.config'))
        if printer == 'Bambu Lab H2S':
            check_arched_joints(archive,doc)
            ranges = ET.fromstring(archive.read('Metadata/layer_config_ranges.xml'))
            # Bambu can serialise metadata in arbitrary order. Layer range
            # indices refer to the build list, not the metadata list.
            names = {obj.get('id'):attr(obj,'name').split('-',2)[2] for obj in doc.findall('object')}
            model = ET.fromstring(archive.read('3D/3dmodel.model'))
            sequence = [names[item.get('objectid')] for item in model.findall('{*}build/{*}item')]
            checked = set()
            for obj in ranges.findall('object'):
                part = sequence[int(obj.get('id'))-1]
                start = 12 if 'rail-test' in part else 42
                band, = obj.findall('range')
                assert float(band.get('min_z')) == start
                assert float(band.get('max_z')) == start+5.6
                assert band.find("option[@opt_key='layer_height']").text == '0.08'
                checked.add(part)
            assert len(ranges)==4 and checked == {'P105.stl','FIT0600.stl','P105-rail-test.stl','FIT0600-rail-test.stl'}
    objects = {o.get("id"):attr(o,"name") for o in doc.findall("object")}
    result = {}
    for p in doc.findall('plate'):
        number = int(attr(p,'plater_id'))
        assert number == len(result)+1
        label = attr(p,'plater_name')
        white = (3,) if printer == 'Bambu Lab H2S' else (3,4)
        assert label and label.startswith('White - ') == (number in white)
        # Each object has a unique plate and copy prefix, e.g. 03-01-lid.stl.
        result[number] = Counter(objects.pop(attr(inst,'object_id')).split('-',2)[2]
                                 for inst in p.findall('model_instance'))
        assert result[number]
    assert not objects
    return result


def kit(project, *numbers):
    return sum((project[n] for n in numbers), Counter())


def check():
    h = plates('MarikoNode-H2S.3mf', 'Bambu Lab H2S', 'ASA')
    m = plates('MarikoNode-A1-mini.3mf', 'Bambu Lab A1 mini', 'PETG')
    assert (len(h),len(m)) == (14,15)
    assert not any('a2-' in part for project in (h,m) for plate in project.values() for part in plate)
    lid = Counter(['lid.stl'])
    clips = Counter({'ribbed.stl':8, 'antenna-clip.stl':1, 'cable-clip.stl':1})
    assert h[3] == lid + clips
    assert m[3] == lid and m[4] == clips + Counter({'key.stl':4, 'keeper.stl':2})
    assert m[5] == Counter({'side.stl':2})
    assert h[13] == m[14] == Counter(['a3-shell.stl','a3-floor.stl'])
    assert h[14] == m[15] == Counter(['front-inlay.stl'])
    assert h[10] == Counter(['P105-rail-test.stl','FIT0600-rail-test.stl'])
    assert not any({'fork.stl','lugs.stl'} & plate.keys() for plate in h.values())
    for panel,name in [(11,'P105'),(12,'FIT0600')]:
        assert h[panel] == Counter({name+'.stl':1,'pin.stl':2,'rear-stop.stl':1})
    for case in (1,2):
        assert h[case] == kit(m,case,case+11)
        assert h[case][f'battery-{case+1}-protected-two-part-frame.stl'] == 1
        base = 'usb-base' if case == 1 else 'base'
        assert h[case][f'battery-{case+1}-protected-two-part-{base}.stl'] == 1
        for angle,outward,side in [(15,4,5),(25,6,7),(45,8,9)]:
            for number,kind in [(outward,'Rear-exit'),(side,'Side')]:
                ends = ('short','tall') if number==side else ('USB','antenna')
                assert h[number] == Counter(f'{kind}-{angle}-{end}.stl' for end in ends)
                for panel in (11,12):
                    assert kit(h,case,3,number,panel).total() == 22
    print('Verified 24 H2S kits, four arched pockets, four fine-layer bands, fit samples and shared mini parts.')


if __name__ == '__main__':
    check()
