"""Curved-rail parts, layer ranges and toolpath checks for the H2S and A1 projects."""
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

from study import b, tm, np, rot, joint, cradle, crop, model, parts, place, panel_transform
import h2s
import plate_plan as plan

# Rotating within the bed keeps the 45 degree outward pair below
# 160 mm in both directions without changing the printing face.
MINI_TURNS = {'Rear-exit-45-antenna': 33, 'Rear-exit-45-USB': -34}
PINS = {'mini': ((57,18), (57,48), (143,25)),
        'h2s': ((64,202), (176,202), (282,202)),
        'a1': ((69,137), (184,137), (224,65))}
CRADLE = {'h2s': (170,146), 'a1': (128,128)}


def sample(holder):
    # Viewer cutaway only. Section of the tall sideways 25° holder. Trim back the plain ends and
    # tie the three fingers together with a short flat foot outside the lugs.
    z = panel_transform(25,90)[2,3]
    fingers = crop(holder,[78,37,31],[0,-68.5,z+20])
    heel = b.box([74,6,10],[0,-84,z+25])
    fork = tm.boolean.union([fingers,heel])
    # Keep the actual lug bases on the bed. This tests both bores and
    # the roof of the central pocket at the full cradle print heights.
    lug = crop(cradle.cradle(False),[50,19.5,24],[0,-69.75,-5.1])
    # Preserve the existing pin dimensions and both snap shoulders.
    for part in (lug, joint.pin().apply_translation([0,-joint.PITCH,joint.Z_PIN])):
        b.clear(fork,place(part,25,90),'coupon fit')
    return rot(fork,90,0),lug


def layouts(printer='h2s'):
    p = parts('B16')
    pairs = {(a,d):pair for a,d,pair in model(p) if d>=0}
    *pins, stop = PINS[printer]
    yield 'clips', [('pin',joint.pin(),*xy) for xy in pins] + [('rear-stop',cradle.key(),*stop)]
    cx, cy = (128,128) if printer == 'a1' else (170,160)
    offset = 63 if printer == 'a1' else 65
    for (a,d), pair in pairs.items():
        tag = 'Side' if d else 'Rear-exit'
        labels = ['short','tall'] if d else ['antenna','USB']
        role = plan.upright(a,d)
        pieces = [(f'{tag}-{a}-{label}',rot(h,-90*s,0),cx-offset*s,cy)
                  for label,h,s in zip(labels,pair,[1,-1])]
        if printer == 'mini':
            for end,(label,mesh,_,_) in zip(labels,pieces):
                key = role + '-' + end
                if key in plan.MINI_UPRIGHTS:
                    yield key, [(label, mesh, 90, 90)]
        else:
            yield role, pieces
    for df in (False,True):
        panel = 'FIT0600' if df else 'P105'
        if panel in plan.PROJECTS[printer]:
            yield panel, [(panel,cradle.cradle(df),*CRADLE[printer])]


def verify_pin(gcode, x0, y0):
    # Cross the slot in the actual toolpaths. Account for 0.42 mm outer walls.
    paths = {}
    for z,kind,x,y,u,w in h2s.extrusions(gcode,.2,7.2):
        if kind not in ('Outer wall','Overhang wall') or abs(y-y0)>8:
            continue
        for dx in (24,38):
            test = x0-.5+dx
            if min(x,u)<=test<max(x,u):
                paths.setdefault((dx,z),[]).append(y+(w-y)*(test-x)/(u-x)-y0)
    for i in range(1,37):
        walls = sorted(paths[24,round(i*.2,2)])
        assert len(walls)==4 and walls[2]-walls[1]>3, 'closed pin slot'
    tips = sorted(paths[38,3.6])
    assert tips[0]<-4.7 and tips[-1]>4.7, 'missing pin tips'


def fine_lips(project,models,printer='h2s'):
    # Bambu numbers layer ranges by one-based object order in the build.
    ranges = ET.Element('objects')
    for i,(name,_) in enumerate(models,1):
        part = name.stem.split('-',2)[2]
        if part not in ('P105','FIT0600'):
            continue
        start = 42 - cradle.DROP[part == "FIT0600"]
        obj=ET.SubElement(ranges,'object',id=str(i))
        for lo,hi,layer in [(12.6,23.0,'0.16'),(start,start+5.6,'0.08')]:
            band=ET.SubElement(obj,'range',min_z=str(lo),max_z=str(hi))
            ET.SubElement(band,'option',opt_key='layer_height').text=layer
    assert len(ranges)==len(set(plan.PANELS) & plan.PROJECTS[printer].keys())
    with ZipFile(project,'a',compression=ZIP_DEFLATED) as archive:
        archive.writestr('Metadata/layer_config_ranges.xml',ET.tostring(ranges,encoding='utf-8',xml_declaration=True))


def verify_lip_paths(tmp, plates, centre):
    cx, cy = centre
    for panel in plan.PANELS:
        if panel not in plates:
            continue
        i = plates[panel]
        df = panel == "FIT0600"
        start = 42 - cradle.DROP[df]
        mid=cx-(44 if df else 15.25)
        # Trace the outside wall at the middle of each flared support.
        # The centre fork already has a vertical wall here.
        outer=[mid+(lo+hi)/2 for lo,hi in cradle.saddles(df) if lo>0 or hi<0]
        ramps={(x,s):{} for x in outer for s in (-1,1)}
        for z,kind,x,y,u,w in h2s.extrusions(tmp/f'plate_{i}.gcode',12.6,23):
            if kind not in ('Outer wall','Overhang wall'): continue
            for station in outer:
                if min(x,u)<=station<max(x,u):
                    pos=y+(w-y)*(station-x)/(u-x)-cy
                    e=ramps[station,1 if pos>0 else -1]
                    e[z]=max(e.get(z,0),abs(pos))
        for k,e in ramps.items():
            values=[e[round(12.6+j*.16,2)] for j in range(66)]
            assert abs(values[0]-64.69)<.06 and abs(values[-1]-80.79)<.06, (i,k)
            assert max(abs(np.diff(values))) < .28, (i,k)
        stations=[mid+x for lo,hi in cradle.saddles(df) for x in (lo+4,(lo+hi)/2,hi-4)]
        paths={(x,s):{} for x in stations for s in (-1,1)}
        for z,kind,x,y,u,w in h2s.extrusions(tmp/f'plate_{i}.gcode',start,start+5.6):
            if kind not in ('Outer wall','Overhang wall'): continue
            for station in stations:
                if min(x,u)<=station<max(x,u):
                    pos=y+(w-y)*(station-x)/(u-x)-cy
                    if 67<abs(pos)<77:
                        e=paths[station,1 if pos>0 else -1]
                        e[z]=min(e.get(z,99),abs(pos))
        for k,e in paths.items():
            values=[e[round(start+j*.08,2)] for j in range(1,71)]
            assert abs(values[0]-(75.76 if df else 75.16)) < .06
            assert abs(values[-1]-(70.01 if df else 68.91)) < .06
            assert max(abs(np.diff(values))) < .28, (i,k)
        print(i,len(paths),'stations passed on curved lips')


def verify_upright_roofs(folder, plates):
    """Check all three bore roofs in each printed fork, including side slopes."""
    for role,plate in plates.items():
        if role not in plan.UPRIGHTS and role not in plan.MINI_UPRIGHTS:
            continue
        # Facets are from the final bed-oriented exports, in plate coordinates.
        files = sorted(folder.glob(f'{plate:02d}-??-*.stl'))
        assert len(files)==(1 if role in plan.MINI_UPRIGHTS else 2)
        roofs = []
        for path in files:
            mesh = tm.load_mesh(path)
            faces = []
            for ids,normal,origin,area in zip(mesh.facets,mesh.facets_normal,
                                               mesh.facets_origin,mesh.facets_area):
                # Exclude the bed and small returns on the two case feet.
                if normal[2]>-.99999 or origin[2]<.01 or area<10:
                    continue
                points = mesh.triangles[ids,:,:2].reshape(-1,2)
                # Use the narrowest projection normal to any triangle edge.
                # A triangulation diagonal is never narrower than the short side.
                edges = np.diff(mesh.triangles[ids,:,:2],axis=1).reshape(-1,2)
                edges /= np.linalg.norm(edges,axis=1)[:,None]
                normals = edges[:,::-1]*[-1,1]
                i = np.argmin(np.ptp(points @ normals.T,axis=0))
                axes = np.column_stack((normals[i],edges[i]))
                uv = points @ axes
                width,length = np.ptp(uv,axis=0)
                assert width<=4.51 and 11.99<=length<=16.01, (path,width,length)
                centre = (uv.min(0)+uv.max(0))/2 @ axes.T
                faces.append((origin[2],centre,axes,length,[]))
            assert len(faces)==3, path
            roofs.extend(faces)
        start = min(r[0] for r in roofs)-.1
        end = max(r[0] for r in roofs)+.3
        for z,kind,x,y,u,v in h2s.extrusions(folder/f'plate_{plate}.gcode',start,end):
            if kind!='Bridge':
                continue
            for top,centre,axes,length,crossings in roofs:
                if abs(z-top)>.3:
                    continue
                (x1,y1),(x2,y2) = (np.array([[x,y],[u,v]])-centre) @ axes
                if x1*x2<0 and abs(y1)<length/2:
                    assert abs(y1-y2)<.1, (plate,z,'bridge runs diagonally')
                    crossings.append(y1)
        for top,centre,axes,length,crossings in roofs:
            assert len(crossings)>20 and np.ptp(crossings)>length-3, (plate,top,centre)


def verify_fork_roofs(folder, plates, centre):
    """Both cradles must bridge across the narrow crown."""
    # Pocket centres in the supplied bed orientations. First full layer
    # over the pocket is 0.16 above its 17 + 3.6 mm roof.
    rows = (centre[1]-70, centre[1]+70)
    for panel in plan.PANELS:
        if panel not in plates:
            continue
        cx = centre[0]-(44 if panel == 'FIT0600' else 15.25)
        plate = plates[panel]
        paths = {cy:[] for cy in rows}
        for _,kind,x,y,u,v in h2s.extrusions(folder/f'plate_{plate}.gcode',20.76,20.76):
            if kind!='Bridge' or not min(x,u)<cx<max(x,u):
                continue
            for cy in rows:
                if abs(y-cy)<9:
                    assert abs(y-v)<.05 and abs(x-u)<7, (plate,x,y,u,v)
                    paths[cy].append(y)
        for cy,lines in paths.items():
            assert len(lines)>=35 and np.ptp(lines)>15, (plate,cy,lines)


def verify_clip_brims(folder, gcode, plates, pins):
    # The layout reserves 10 mm per part. Compare the first-layer
    # wall and brim extents within each separate footprint.
    first = list(h2s.extrusions(gcode,.2,.2))
    def points(feature):
        return np.array([(x,y,u,v) for _,kind,x,y,u,v in first
                         if kind == feature]).reshape(-1,2)
    wall, brim = points('Outer wall'), points('Brim')
    objects = list(folder.glob(f"{plates['clips']:02d}-??-*.stl"))
    assert len(objects) == 13
    for obj in objects:
        lo,hi = tm.load_mesh(obj).bounds[:,:2]
        def extent(xy):
            local = xy[((xy >= lo-10) & (xy <= hi+10)).all(axis=1)]
            assert len(local), obj
            return np.array([local.min(axis=0), local.max(axis=0)])
        growth = (extent(brim)-extent(wall))*[[-1],[1]]
        assert np.all(growth > 8.5), (obj, growth)


    # Cross the wide head and both fork tips outside the 85 mm pin.
    # Count only brim, ignoring the removable strip inside the slot.
    for cx,cy in pins:
        ends = {(dy,side):[] for dy in (-2.2,2.2) for side in (-1,1)}
        for _,kind,x,y,u,v in h2s.extrusions(gcode,.2,.2):
            if kind != 'Brim':
                continue
            for (dy,side),hits in ends.items():
                row = cy + dy
                if min(y,v) <= row < max(y,v):
                    distance = side*(x+(row-y)*(u-x)/(v-y)-cx)
                    if 42.5 < distance < 55:
                        hits.append(distance)
        assert all(len(hits)==20 and np.ptp(hits)>8.5 for hits in ends.values()), ends


def check_solar(folder,printer='h2s'):
    plates = plan.numbers(plan.PROJECTS[printer])
    *pins, stop = PINS[printer]
    cx,cy = CRADLE.get(printer,(90,90))
    verify_upright_roofs(folder, plates)
    verify_fork_roofs(folder, plates, (cx,cy))
    clips = folder/f"plate_{plates['clips']}.gcode"
    verify_clip_brims(folder,clips,plates,pins)
    for x,y in pins:
        verify_pin(clips,x,y)
    centre = cradle.key().bounds[:,0].mean()
    verify_pin(clips,stop[0]-centre-20+.5,stop[1])
    assert not any(kind == 'Sparse infill' for _,kind,*_ in h2s.extrusions(clips,.2,12))
    for panel in plan.PANELS:
        if panel not in plates:
            continue
        # Cross both far ends of the long rails on layer one. The 8 mm
        # outer brim gives 16 passes with the standard 0.5 mm first bead.
        gcode = folder/f'plate_{plates[panel]}.gcode'
        rows = {cy-57.5:[],cy+57.5:[]}
        for _,kind,x,y,u,v in h2s.extrusions(gcode,.2,.2):
            if kind != 'Brim' or x < cx+115:
                continue
            for row, hits in rows.items():
                if min(y,v) <= row < max(y,v):
                    hits.append(x+(row-y)*(u-x)/(v-y))
        assert all(len(hits)>=16 and np.ptp(hits)>6.7 for hits in rows.values()), rows
    if printer != 'mini':
        verify_lip_paths(folder,plates,(cx,cy))


def reinforce_feet(project, models, printer='h2s'):
    """Local infill modifiers for the two latch springs on each printed upright."""
    from uuid import uuid4
    core = '{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
    prod = '{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
    ET.register_namespace('',core[1:-1])
    ET.register_namespace('p',prod[1:-1])
    temp = project.with_suffix('.tmp')
    with ZipFile(project) as src, ZipFile(temp,'w',ZIP_DEFLATED) as dst:
        doc = ET.fromstring(src.read('3D/3dmodel.model'))
        config = ET.fromstring(src.read('Metadata/model_settings.config'))
        settings = {obj.get('id'):obj for obj in config.findall('object')}
        objects = {obj.get('id'):obj for obj in doc.findall('.//{*}object')}
        uid = max(map(int, objects))+1
        edits = {}
        for (file,mesh),item in zip(models,doc.findall('.//{*}item'),strict=True):
            role = file.stem.split('-',2)[2]
            if not role.startswith(('Side-', 'Rear-exit-')):
                continue
            sign = 1 if role.endswith(('-antenna','-short')) else -1
            oid = item.get('objectid')
            components = objects[oid].find(core+'components')
            source = components[0]
            path = source.get(prod+'path')
            entry = path.lstrip('/')
            data = ET.fromstring(src.read(entry))
            resources = data.find(core+'resources')
            pivot = np.fromstring(source.get('transform'),sep=' ')[-3:]
            # The second upright prints mirrored in XY. Datum in the original
            # upright is X0, Z29.24 at the foot and Y99 against the bed.
            # Undo a diagonal bed turn to locate the latch pads, then turn
            # the modifier boxes and their centres about the same bed origin.
            turn = MINI_TURNS.get(role,0) if printer == 'mini' else 0
            rotation = tm.transformations.rotation_matrix(np.deg2rad(turn),[0,0,1])
            local = (mesh.vertices-mesh.bounds.mean(axis=0)) @ rotation[:3,:3]
            width, height, depth = np.ptp(local,axis=0)
            offset = (local.min(axis=0)+local.max(axis=0))/2
            for x in (-47.65,28.35):
                pad = offset + [(x+51.85-width/2)*sign, (62-29.24-height/2)*sign, 7.5-depth/2]
                centre = pivot + rotation[:3,:3] @ pad
                cube = tm.creation.box(extents=[9.6,32,16], transform=rotation)
                vol = ET.SubElement(resources,core+'object',id=str(uid),type='model')
                vol.set(prod+'UUID',str(uuid4()))
                geo = ET.SubElement(vol,core+'mesh')
                verts = ET.SubElement(geo,core+'vertices')
                tris = ET.SubElement(geo,core+'triangles')
                for xyz in cube.vertices:
                    ET.SubElement(verts,core+'vertex',dict(zip('xyz',map(str,xyz))))
                for ids in cube.faces:
                    ET.SubElement(tris,core+'triangle',dict(zip(('v1','v2','v3'),map(str,ids))))
                matrix = np.eye(4)
                matrix[:3,3] = centre
                ET.SubElement(components,core+'component',{
                    prod+'path':path,prod+'UUID':str(uuid4()),'objectid':str(uid),
                    'transform':' '.join(map(str,matrix.T[:,:3].flat))})
                part = ET.SubElement(settings[oid],'part',id=str(uid),subtype='modifier_part',uuid=str(uuid4()))
                for key,value in dict(name='Solid latch',matrix=' '.join(map(str,matrix.flat)),
                                      top_shell_layers='90').items():
                    ET.SubElement(part,'metadata',key=key,value=value)
                uid+=1
            edits[entry]=data
        assert len(edits)==(len(plan.MINI_UPRIGHTS) if printer=='mini' else 2*len(plan.UPRIGHTS))
        edits.update({'3D/3dmodel.model':doc,'Metadata/model_settings.config':config})
        for key in src.namelist():
            dst.writestr(key,ET.tostring(edits[key],encoding='utf-8',xml_declaration=True)
                         if key in edits else src.read(key))
    temp.replace(project)
