"""Compare plate selections in the two shipped, unsliced Bambu projects."""
from collections import Counter
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[4]


def attr(item, key):
    return item.find(f"metadata[@key='{key}']").get('value')


def plates(name, printer, material):
    with ZipFile(ROOT / name) as archive:
        assert archive.testzip() is None
        cfg = json.loads(archive.read('Metadata/project_settings.config'))
        assert cfg['printer_model'] == printer
        assert cfg['filament_type'] == [material]
        assert cfg['nozzle_diameter'] == ['0.4'] and cfg['enable_support'] == '0'
        doc = ET.fromstring(archive.read('Metadata/model_settings.config'))
    objects = {o.get('id'):attr(o,'name') for o in doc.findall('object')}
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
    assert (len(h),len(m)) == (12,15)
    for case in (1,2):
        for tilt in (6,7,8):
            full = kit(h,case,3,4,5,tilt,9)
            small = kit(m,case,3,4,5,6,7,case+11,tilt+2,tilt+2,11,11)
            assert full == small, (case, tilt, full-small, small-full)
            assert full.total() == 30 and full['ribbed.stl'] == 8
            assert full['antenna-clip.stl'] == full['cable-clip.stl'] == 1
            assert full[f'battery-{case+1}-protected-two-part-frame.stl'] == 1
    assert h[11] == Counter(['a3-shell.stl','a3-back.stl','a3-floor.stl'])
    assert not any('a2-' in part for project in (h,m) for plate in project.values() for part in plate)
    assert h[10] == Counter(['fit0600-rf.stl','fit0600-usb.stl'])
    for i in (11,12):
        assert h[i] == m[i+3]
    lid = Counter(['lid.stl'])
    clips = Counter({'ribbed.stl':8, 'key.stl':4, 'keeper.stl':2,
                     'antenna-clip.stl':1, 'cable-clip.stl':1})
    assert h[3] == lid + clips
    assert m[3] == lid and m[4] == clips
    assert h[4] == kit(m,5,6) and h[5] == m[7]
    assert m[5] == Counter({'side.stl':2})
    print('Six P105 kits, FIT0600 rails and optional plates verified.')


if __name__ == '__main__':
    check()
