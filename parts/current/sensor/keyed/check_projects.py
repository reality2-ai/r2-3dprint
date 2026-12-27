"""Check saved Bambu projects, plate guides and both offline viewers."""
from collections import Counter
import json
import math
from pathlib import Path
from struct import unpack_from
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import plate_guide
import plate_plan as plan

ROOT = Path(__file__).resolve().parents[4]/'sensor'


def attr(item, key):
    return item.find(f"metadata[@key='{key}']").get('value')


def check_front_wall(vertices):
    """Reject a shell with the former shallow pocket or missing backing."""
    # Bambu stores each mesh about its bounding box centre. At the front
    # wall, X = 54 at the rim. Measure normal to the 0.75 degree draft.
    angle = math.radians(.75)
    depths = [round((69-x)*math.cos(angle)+(z-34.9)*math.sin(angle),2)
              for x,y,z in vertices if x>63 and abs(y)<22.1 and -33<z<18]
    assert depths.count(1.6)>100, 'missing glue recess'
    assert depths.count(1.2)>=6*16, 'missing seating stops'
    assert depths.count(3.85)>=4, 'missing local wall backing'


def check_accessory(part, vertices):
    # All three saved projects must use the current printable clips.
    # Compare all STL vertices, independent of triangle ordering or plate position.
    stl = (Path(__file__).parent/'stl'/part).read_bytes()
    count, = unpack_from('<I',stl,80)
    source = [unpack_from('<3f',stl,96+50*i+12*j) for i in range(count) for j in range(3)]
    lo = [min(row) for row in zip(*source)]
    hi = [max(row) for row in zip(*source)]
    if part == 'antenna-clip.stl':
        assert abs(hi[2]-lo[2]-5.6)<.001 and abs(lo[1]-84.6)<.001 and hi[1]<123
    else:
        assert abs(hi[2]-lo[2]-4)<.001 and abs(lo[1]-85.2)<.001
    def normal(points):
        start = [min(row) for row in zip(*points)]
        return sorted(set(tuple(round(x-y,2) for x,y in zip(point,start)) for point in points))
    # Bambu rounds mesh coordinates. Allow a neighbouring bin at a rounding boundary.
    stock = set(normal(source))
    actual = set(normal(vertices))
    for a,b in ((stock,actual),(actual,stock)):
        for x,y,z in a-b:
            assert any((round(x+i/100,2),round(y+j/100,2),round(z+k/100,2)) in b
                       for i in (-1,0,1) for j in (-1,0,1) for k in (-1,0,1)), (x,y,z)


def check_geometry(archive, doc, labels):
    model = ET.fromstring(archive.read('3D/3dmodel.model'))
    components = {o.get('id'):o.find('.//{*}component') for o in model.iterfind('.//{*}object')}
    expected = {panel+'.stl':2 for panel in plan.PANELS if panel in labels}
    cases = {'B14.stl','B16.stl','antenna-clip.stl','cable-clip.stl'}
    for obj in doc.findall('object'):
        part = attr(obj,'name').split('-',2)[2]
        if part not in expected and part not in cases:
            continue
        component = components[obj.get('id')]
        path = next(v for k,v in component.attrib.items() if k.endswith('}path'))
        mesh = ET.fromstring(archive.read(path.lstrip('/')))
        vertices = [tuple(float(v.get(axis)) for axis in 'xyz')
                    for v in mesh.iterfind('.//{*}vertex')]
        if part in cases:
            if part.endswith('-clip.stl'):
                check_accessory(part,vertices)
            else:
                check_front_wall(vertices)
            cases.remove(part)
            continue
        bed = min(z for x,y,z in vertices)
        # Both stops taper 0.5 mm over 12 mm, with a 56 mm centre opening.
        back = min(x for x,y,z in vertices)
        top = 29.6 if part == 'FIT0600.stl' else 27.5
        # Coordinates from the rear of the frame and the bed. Check both
        # rails, including the extra forward hook on the FIT0600.
        df = part=='FIT0600.stl'
        floor = 23.15 if df else 24
        for side in (-1,1):
            def stations(y,height):
                return {round(x-back,2) for x,v,z in vertices
                        if abs(v-side*y)<.001 and abs(z-bed-height)<.001}
            # Both ends of the sloping stop have the same 0.2 mm bevel.
            # Check the top lands and the full-width faces just below.
            for y,height in ((28,top),(40,top-.5)):
                assert stations(y,height) == {.2,9.35}, (part,side,y)
                assert stations(y,height-.2) == {0,9.55}, (part,side,y)
            # Full 12 mm seat and 8 mm runouts, including the two shoulders
            # next to the centre fork. The rear tie ends 12 mm from the back.
            fronts = {177,200,251,296} if df else {206,238.5}
            assert {12,32,79.25,128.75,*fronts} <= stations(49,floor), part
            ramps = {169,208,243} if df else {198}
            assert {40,71.25,136.75,*ramps} <= stations(49,21.5), part
            # The entry clears the pin head. Forward supports start lower
            # and the end chamfer clips the last one on the long panel.
            # At Y65 the R8 flare ends 8 - sqrt(48) mm past the 32 mm seat.
            assert {0,33.07} <= stations(65,12.6), part
            assert {0,32,*fronts} <= stations(81,22.6), part
            feet = {169,200,208,243,277.6} if df else {198,238.5}
            assert feet <= stations(61,2.6), part
        # Lugs down. Each crown is 3.7 mm wide and runs 18 mm across
        # the pocket. The 45° slopes close 6.4 mm on either side.
        crown = {(round(x,3),round(y,3)) for x,y,z in vertices
                 if abs(z-bed-20.6)<.001 and abs(y)>=60}
        assert crown, f'{part} has no arched joint'
        # Outer ramp corners also lie on the crown plane. Only the two
        # edges of the bridge run the entire length of both pockets.
        left, right = sorted(x for x,n in Counter(x for x,y in crown).items() if n==4)
        assert abs(right-left-3.7)<.01, (part,left,right)
        ends = sorted({y for x,y in crown})
        assert len(ends)==2*expected.pop(part), (part,ends)
        assert all(abs(b-a-18)<.01 for a,b in zip(ends[::2],ends[1::2])), (part,ends)
        assert all((x,y) in crown for x in (left,right) for y in ends), part
    assert not expected and not cases, (expected, cases)


def plates(name, printer, material, labels):
    with ZipFile(ROOT / name) as archive:
        assert archive.testzip() is None
        cfg = json.loads(archive.read('Metadata/project_settings.config'))
        assert cfg['printer_model'] == printer
        assert cfg['curr_bed_type'] == 'Textured PEI Plate'
        assert cfg['filament_type'] == [material]
        assert float(cfg['brim_object_gap']) == .05
        assert cfg['nozzle_diameter'] == ['0.4'] and cfg['enable_support'] == '0'
        doc = ET.fromstring(archive.read('Metadata/model_settings.config'))
        check_geometry(archive, doc, labels)
        for obj in doc.findall('object'):
            settings = {m.get('key'):m.get('value') for m in obj.findall('metadata')}
            if settings.get('brim_type',cfg['brim_type']) != 'no_brim':
                assert float(settings.get('brim_object_gap',cfg['brim_object_gap'])) == .05
            number = int(attr(obj,'name').split('-',1)[0])
            role = list(labels)[number-1]
            if role == 'clips':
                assert attr(obj,'wall_loops') == '5'
                assert attr(obj,'top_shell_layers') == '60'
                assert attr(obj,'brim_type') == 'outer_only'
                assert attr(obj,'brim_width') == '10'
                assert float(attr(obj,'brim_object_gap')) == .05
            if role in plan.PANELS:
                assert attr(obj,'brim_type') == 'outer_only' and attr(obj,'brim_width') == '8'
            if printer == 'Bambu Lab H2S' and (role in plan.PANELS or role in plan.UPRIGHTS):
                assert attr(obj,'brim_type') == 'outer_only'
                assert attr(obj,'brim_width') == '8'
                assert float(attr(obj,'brim_object_gap')) == .05
            mods = obj.findall("part[@subtype='modifier_part']")
            if attr(obj,'name').split('-',2)[2] in ('B14.stl','B16.stl'):
                overrides = {m.get('key'):m.get('value') for m in obj.findall('metadata')}
                assert attr(obj,'top_shell_layers')=='8'
                assert Counter(attr(m,'name') for m in mods)=={
                    'Solid socket':4,'Socket roof':4,'Track reinforcement':2}
                assert all(attr(m,'wall_loops')==overrides.get('wall_loops',cfg['wall_loops']) for m in mods if attr(m,'name')=='Solid socket')
                assert all(attr(m,'wall_loops')=='2' for m in mods if attr(m,'name')=='Socket roof')
                assert all(attr(m,'top_shell_layers')=='90' for m in mods if attr(m,'name')=='Track reinforcement')
                assert all(attr(m,'top_shell_layers')=='100' and attr(m,'bridge_angle')=='90' for m in mods if attr(m,'name')=='Socket roof')
                assert all(attr(m,'top_shell_layers')=='350' for m in mods if attr(m,'name')=='Solid socket')
            elif role in plan.UPRIGHTS or role in plan.MINI_UPRIGHTS:
                assert Counter(attr(m,'name') for m in mods)=={'Solid foot':2,'Solid fork':1}
                assert all(attr(m,'top_shell_layers')=='100' for m in mods if attr(m,'name')=='Solid foot')
            elif role in plan.PANELS:
                assert [attr(m,'name') for m in mods]==['Solid lugs']*2
            else:
                assert not mods
            for m in mods:
                if attr(m,'name') in ('Solid fork','Solid lugs'):
                    assert attr(m,'wall_loops')=='2' and attr(m,'top_shell_layers')=='350'
            assert not obj.findall(".//metadata[@key='sparse_infill_pattern']")
        if 'P105' in labels:
            ranges = ET.fromstring(archive.read('Metadata/layer_config_ranges.xml'))
            # Bambu can serialise metadata in arbitrary order. Layer range
            # indices refer to the build list, not the metadata list.
            names = {obj.get('id'):attr(obj,'name').split('-',2)[2] for obj in doc.findall('object')}
            model = ET.fromstring(archive.read('3D/3dmodel.model'))
            sequence = [names[item.get('objectid')] for item in model.findall('{*}build/{*}item')]
            checked = set()
            for obj in ranges.findall('object'):
                part = sequence[int(obj.get('id'))-1]
                start = {'P105.stl':27, 'FIT0600.stl':28.6}[part]
                bands = [(float(band.get('min_z')),float(band.get('max_z')),
                          band.find("option[@opt_key='layer_height']").text)
                         for band in obj.findall('range')]
                assert bands == [(12.6,23.0,'0.16'),(start,start+5.6,'0.08')], (part,bands)
                checked.add(part)
            assert len(ranges)==len(checked) and checked == {p+'.stl' for p in plan.PANELS if p in labels}
    objects = {o.get("id"):attr(o,"name") for o in doc.findall("object")}
    result = {}
    for (role, label), p in zip(labels.items(), doc.findall('plate'), strict=True):
        number = int(attr(p,'plater_id'))
        assert number == len(result)+1
        assert attr(p,'plater_name') == label, (name,number,label)
        assert label.startswith('White - ') == (role in ('white','clips'))
        result[role] = Counter()
        for inst in p.findall('model_instance'):
            obj = objects.pop(attr(inst,'object_id'))
            prefix, _, part = obj.split('-',2)
            assert int(prefix) == number, (name,number,obj)
            result[role][part] += 1
        assert result[role]
    assert not objects
    return result


def kit(project, *roles):
    return sum((project[n] for n in roles), Counter())


def check_viewers():
    sensor = Path(__file__).resolve().parents[1]
    for page in (sensor/'tree-solar/Tree-solar.html', sensor/'view/MarikoNode-73.html'):
        data = page.read_bytes().split(b'const treePoses=',1)[1].split(b',treeData=',1)[0]
        poses = json.loads(data)
        assert poses['plates'] == plan.viewer_plates(), f'Rebuild {page.name}'
        assert {k for k in poses if k.startswith('A')} == {
            k for k in poses['plates'] if k.startswith('A')}, page.name


def check():
    h = plates('MarikoNode-H2S.3mf', 'Bambu Lab H2S', 'ASA', plan.H2S)
    a = plates('MarikoNode-A1.3mf', 'Bambu Lab A1', 'PETG', plan.A1)
    assert a == {k:v for k,v in h.items() if k != 'FIT0600'}
    assert all(plan.numbers(plan.A1)[k]==plan.numbers(plan.H2S)[k] for k in a if k not in plan.OPTIONAL)
    m = plates('MarikoNode-A1-mini.3mf', 'Bambu Lab A1 mini', 'PETG', plan.MINI)
    assert (len(h),len(m)) == (14,19)
    assert not any('a2-' in part for project in (h,m) for plate in project.values() for part in plate)
    lid = Counter(['lid.stl'])
    clips = Counter({'ribbed.stl':8, 'antenna-clip.stl':1, 'cable-clip.stl':1})
    assert h['white'] == lid
    assert h['clips'] == clips + Counter({'pin.stl':2})
    assert m['white'] == lid and m['clips'] == h['clips']
    for role in plan.UPRIGHTS:
        singles = [key for key in plan.MINI_UPRIGHTS if key.startswith(role+'-')]
        expected = h[role].copy()
        if role=='side45':
            del expected['Side-45-tall.stl']
        assert kit(m,*singles) == expected and all(m[key].total()==1 for key in singles)
    assert h['pod'] == m['pod'] == Counter(['a3-shell.stl','a3-floor.stl'])
    assert h['tree'] == m['tree'] == Counter(['front-inlay.stl'])
    assert not any(part.endswith('-rail-test.stl') for plate in h.values() for part in plate)
    assert not any({'fork.stl','lugs.stl'} & plate.keys() for plate in h.values())
    for panel in ('P105','FIT0600'):
        assert h[panel] == Counter({panel+'.stl':1})
    for case, holder, count, base in [('B14','holder14',2,'usb-base'), ('B16','holder16',3,'base')]:
        assert m[case] == Counter([case+'.stl'])
        assert h[case] == kit(m,case,holder)
        assert m[holder] == Counter({f'battery-{count}-protected-two-part-frame.stl':1,
                                     f'battery-{count}-protected-two-part-{base}.stl':1,
                                     'gasket-joiner.stl':2})
        for angle in (15,25,45):
            for role,kind,ends in [('rear','Rear-exit',('USB','antenna')),
                                   ('side','Side',('short','tall'))]:
                pair = role + str(angle)
                assert h[pair] == Counter(f'{kind}-{angle}-{end}.stl' for end in ends)
                for panel in ('P105','FIT0600'):
                    assert kit(h,case,'white','clips',pair,panel).total() == 21
    with ZipFile(ROOT/'MarikoNode-STLs.zip') as archive:
        assert archive.testzip() is None
        sensor = Path(__file__).resolve().parents[1]
        assert archive.read('MarikoNode-STLs/README.md') == (sensor/'print/other-printers.md').read_bytes()
        for label,n in plan.numbers(plan.H2S).items():
            folder = f'MarikoNode-STLs/{n:02} - {plan.H2S[label]}/'
            copies = sum(int(Path(p).name.split('x ',1)[0]) for p in archive.namelist() if p.startswith(folder))
            assert copies == h[label].total(), (label, copies)
    plate_guide.update()
    check_viewers()
    print('Verified 24 H2S and 12 A1 kits, six arched pockets, six fine-layer bands, mini parts, guides and viewers.')


if __name__ == '__main__':
    check()
