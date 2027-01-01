"""Curved-rail parts, layer ranges and toolpath checks for the H2S and A1 projects."""
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
import json

from study import b, tm, np, rot, joint, cradle, crop, model, parts, place, panel_transform
import h2s
import plate_plan as plan
from dovetail import CENTRES, HEAD, FIT_CLEARANCE, BACK_RELIEF, Z, tail
FOOT_OFFSETS=(7,7+CENTRES[1]-CENTRES[0])
FOOT_BOTTOM=tail().bounds[0,2]

# Rotating within the bed keeps the 45 degree outward pair below
# 160 mm in both directions without changing the printing face.
MINI_TURNS = {'Rear-exit-45-antenna': 33, 'Rear-exit-45-USB': -34}
PINS = {'mini': ((57,18), (57,48)),
        'h2s': ((64,202), (176,202)),
        'a1': ((69,137), (184,137))}
CRADLE = {'h2s': (170,146), 'a1': (128,128)}


def socket_webs():
    """Print-only sacrificial banks under the unsupported socket lip."""
    # Restore the earlier receiver's 0.55 mm break-away support. The new
    # tapered lip starts progressively along X, so support its whole edge.
    # Leave both ends free of the side walls to make removal easier.
    return tm.boolean.union([
        b.box([13.9,.55,28], [side*(station+.05),side*88.225,42])
        for side in (-1,1) for station in CENTRES])


def supported_case(case):
    """Assembly CAD stays clean; printer exports include removable webs."""
    result = tm.boolean.union([case,socket_webs()])
    assert result.is_volume and result.body_count==1
    np.testing.assert_allclose(result.bounds,case.bounds,atol=.0001)
    added=tm.boolean.difference([result,case])
    assert added.is_volume and added.body_count==4
    return result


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
    pins = PINS[printer]
    yield 'clips', [('pin',joint.pin(),*xy) for xy in pins]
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
        for dx in (24,34,38):
            test = x0-.5+dx
            if min(x,u)<=test<max(x,u):
                paths.setdefault((dx,z),[]).append(y+(w-y)*(test-x)/(u-x)-y0)
    for i in range(1,37):
        walls = sorted(paths[24,round(i*.2,2)])
        # Two outer wall centrelines add ~0.42 mm to the measured gap.
        # Bed compensation widens the first layer gap by up to 0.38 mm.
        limit = 3.06 if i == 1 else 2.81
        assert len(walls)==4 and 2.43<walls[2]-walls[1]<limit, ('pin root',walls)
        tips = sorted(paths[34,round(i*.2,2)])
        assert len(tips)==4 and 3<tips[2]-tips[1]<3.42, ('pin release',tips)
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
        for z,kind,x,y,u,w in h2s.extrusions(tmp/f'plate_{i}.gcode',2.6,23):
            if kind not in ('Outer wall','Overhang wall'): continue
            for station in outer:
                if min(x,u)<=station<max(x,u):
                    pos=y+(w-y)*(station-x)/(u-x)-cy
                    e=ramps[station,1 if pos>0 else -1]
                    e[z]=max(e.get(z,0),abs(pos))
        for k,e in ramps.items():
            # The pin head passes under the rear saddle. Forward braces
            # slope at 45° for 6 mm longer before the fine layer band.
            rear = k[0] < mid
            values=[e[round(2.6+j*.2,2)] for j in range(50)]
            values.extend(e[round(12.6+j*.16,2)] for j in range(66))
            assert abs(values[0]-60.79)<.06 and abs(values[-1]-80.79)<.06, (i,k)
            assert abs(values[50]-(64.69 if rear else 70.69))<.06, (i,k)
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


def check_socket_roofs(gcode, centre):
    """Check bridging across the 3.1 mm head pocket, between wall and slope."""
    cx,cy = centre[0]+15,centre[1]
    found=set()
    for z,kind,x,y,u,v in h2s.extrusions(gcode,54.6,55.8):
        if kind not in ('Bridge','Overhang wall'):continue
        for side in (-1,1):
            for station in CENTRES:
                mx,my=((x+u)/2-cx)*side,((y+v)/2-cy)*side
                if kind=='Bridge' and abs(u-x)<.1 and abs(v-y)>1 and abs(mx-station)<6 and 81.7<my<85.1:
                    found.add((side,station))
    assert len(found)==4,(gcode,found)
    check_socket_web_paths(gcode,centre)


def check_socket_web_paths(gcode, centre):
    """Every web is actually extruded up to the first roof layers."""
    cx,cy = centre[0]+15,centre[1]
    rows={(side,station):set() for side in (-1,1) for station in CENTRES}
    for z,kind,x,y,u,v in h2s.extrusions(gcode,34,51):
        if abs(u-x)<10:continue
        for side,station in rows:
            a,b=((x-cx)*side-station,(u-cx)*side-station)
            c,d=((y-cy)*side,(v-cy)*side)
            if min(a,b)<-5 and max(a,b)>5 and min(c,d)>87.94 and max(c,d)<88.51:
                rows[side,station].add(z)
    expected={round(34+.2*i,2) for i in range(86)}
    for key,layers in rows.items():
        assert expected<=layers,(gcode,'missing break-away web',key,sorted(expected-layers))


def check_socket_wall_paths(gcode, centre):
    """Outside walls cross the socket modifier edges without a restart."""
    cx,cy = centre[0]+15,centre[1]
    levels = {z:set() for z in (20,40,50)}
    for z,kind,x,y,u,v in h2s.extrusions(gcode,20,50):
        if z not in levels or kind!='Outer wall':continue
        x,u,y,v = x-cx,u-cx,y-cy,v-cy
        if not 51<abs((x+u)/2)<54:continue
        for sign in (-1,1):
            if min(y,v)<sign*73.5<max(y,v):
                levels[z].add((1 if x>0 else -1,sign))
    for z,crossings in levels.items():
        assert len(crossings)==4,(gcode,'socket wall interruption',z,crossings)


def check_solid_joints(gcode, shells=None, uprights=()):
    """Check sliced material in the sockets or both feet of each bed-oriented upright."""
    slides = []
    if shells is not None:
        cx,cy = shells
        zones = [(cx+15+side*x,cy+side*81.5,1,0) for x in CENTRES for side in (-1,1)]
        half_x,half_y,lo,hi = 10.4,7,6,62
    else:
        zones = []
        for path in uprights:
            role = path.stem.split('-',2)[2]
            a = np.deg2rad(MINI_TURNS.get(role,0) if len(uprights)==1 else 0)
            c,s = np.cos(a),np.sin(a)
            rotation = np.array([[c,-s],[s,c]])
            flat = tm.load_mesh(path).vertices[:,:2] @ rotation
            sign = 1 if role.endswith(('-antenna','-short')) else -1
            corner = flat.min(0) if sign==1 else flat.max(0)
            for x in FOOT_OFFSETS:
                u,v = rotation @ (corner + sign*np.array([x,24]))
                zones.append((u,v,c,s))
                # Centre of the key relative to the foot modifier. Both
                # local bed axes reverse on the second upright.
                a0,b0 = rotation @ (corner + sign*np.array([x,Z-FOOT_BOTTOM]))
                slides.append((a0,b0,c,s,{}))
        half_x,half_y,lo,hi = 10.5,24,0,17
    assert len(zones) in (2,4)
    seen = set()
    for z,kind,x,y,u,v in h2s.extrusions(gcode,lo,hi):
        if slides and z>=14:
            assert not kind.startswith('Support'), (gcode,z,kind)
            if kind in ('Outer wall','Overhang wall'):
                for cx,cy,c,s,rows in slides:
                    a = c*(x-cx)+s*(y-cy)
                    d = c*(u-cx)+s*(v-cy)
                    if min(a,d)<=0<max(a,d):
                        t = a/(a-d)
                        height = c*(y-cy+t*(v-y))-s*(x-cx+t*(u-x))
                        if abs(height)<14:
                            rows.setdefault(z,[]).append(height)
        if kind not in ('Sparse infill','Internal solid infill','Inner wall'):
            continue
        if kind!='Sparse infill' and len(seen)==len(zones):
            continue
        px,py = (x+u)/2,(y+v)/2
        for i,(cx,cy,c,s) in enumerate(zones):
            dx,dy = px-cx,py-cy
            if abs(c*dx+s*dy)<half_x and abs(c*dy-s*dx)<half_y:
                assert kind!='Sparse infill', (gcode,i,z,px,py)
                seen.add(i)
    assert len(seen)==len(zones), (gcode,seen)
    # The broad head reaches both shoulders throughout its 2.8 mm depth.
    for cx,cy,_,_,rows in slides:
        # The selected 0.05 mm back relief must restore the Z17 head layer,
        # matching the tested coupon. The earlier 0.15 relief ended at Z16.8.
        head_top=round((17-BACK_RELIEF)/.2)*.2
        assert round(head_top,2) in rows,(gcode,'missing back-face layer',head_top)
        head={z:values for z,values in rows.items() if 14.4<=z<=head_top+.001}
        assert len(head)>=12,(gcode,cx,cy,head)
        for z,values in head.items():
            # Outer-wall centrelines sit inside the relieved CAD boundary.
            # Check both sides: retain the broad head and reject the old,
            # unrelieved profile. The print datum moves with its bottom edge.
            half=HEAD-FIT_CLEARANCE
            assert half-.5 < -min(values) < half-.1,(gcode,z,values)
            assert half-.5 < max(values) < half-.1,(gcode,z,values)


def bore_roofs(mesh):
    """Locate the three flat bore crowns in the actual print orientation."""
    faces = []
    for ids,normal,origin,area in zip(mesh.facets,mesh.facets_normal,
                                       mesh.facets_origin,mesh.facets_area):
        # Exclude the bed and small returns on the two case feet.
        if normal[2]>-.99999 or origin[2]<.01 or area<10:
            continue
        points = mesh.triangles[ids,:,:2].reshape(-1,2)
        # Use the narrowest projection normal to any triangle edge.
        # A triangulation diagonal is never narrower than the short side.
        triangles = mesh.triangles[ids,:,:2]
        edges = (np.roll(triangles,-1,axis=1)-triangles).reshape(-1,2)
        edges /= np.linalg.norm(edges,axis=1)[:,None]
        normals = edges[:,::-1]*[-1,1]
        i = np.argmin(np.ptp(points @ normals.T,axis=0))
        axes = np.column_stack((normals[i],edges[i]))
        uv = points @ axes
        width,length = np.ptp(uv,axis=0)
        assert width<=4.51 and 11.99<=length<=16.01, (mesh.bounds,width,length)
        centre = (uv.min(0)+uv.max(0))/2 @ axes.T
        faces.append((origin[2],centre,axes,length,[]))
    assert len(faces)==3, faces
    return faces


def check_pin_fill(gcode, bearings):
    """Check both sides of every pin hole, including the roots behind it."""
    # Coordinates from the bearing geometry, independent of modifier boxes.
    # Each region is centred on one hole, with its long axis along the pin.
    seen = set()
    for z,kind,x,y,u,v in h2s.extrusions(gcode,.2,max(b[-1] for b in bearings)):
        if kind not in ('Sparse infill','Internal solid infill'):
            continue
        if kind!='Sparse infill' and len(seen)==len(bearings):
            continue
        for i,(cx,cy,c,s,half_length,half_width,top) in enumerate(bearings):
            if z>top:
                continue
            dx,dy=(x+u)/2-cx,(y+v)/2-cy
            if abs(c*dx+s*dy)<half_length and abs(c*dy-s*dx)<half_width:
                assert kind!='Sparse infill', (gcode,'sparse pin joint',i,z,x,y)
                seen.add(i)
    assert len(seen)==len(bearings), (gcode,'missing solid pin joint',seen)


def verify_upright_roofs(folder, plates):
    """Check all three bore roofs in each printed fork, including side slopes."""
    for role,plate in plates.items():
        if role not in plan.UPRIGHTS and role not in plan.MINI_UPRIGHTS:
            continue
        # Facets are from the final bed-oriented exports, in plate coordinates.
        files = sorted(folder.glob(f'{plate:02d}-??-*.stl'))
        assert len(files)==(1 if role in plan.MINI_UPRIGHTS else 2)
        check_solid_joints(folder/f'plate_{plate}.gcode',uprights=files)
        roofs = []
        for path in files:
            mesh = tm.load_mesh(path)
            roofs.extend(bore_roofs(mesh))
        bearings = [(*centre,*axes[:,1],length/2-.5,7,top+3.5)
                    for top,centre,axes,length,_ in roofs]
        check_pin_fill(folder/f'plate_{plate}.gcode',bearings)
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
        gcode = folder/f'plate_{plate}.gcode'
        bearings = [(cx+dx,cy,1,0,7.75,14,24) for cy in rows for dx in (-16.5,16.5)]
        check_pin_fill(gcode,bearings)
        # Check each of the four cradle bore bridges as well as the two
        # central arches. Cross the opening perpendicular to the pin axis.
        bores = {(px,py):[] for px,py,*_ in bearings}
        for _,kind,x,y,u,v in h2s.extrusions(gcode,12.4,12.6):
            if kind!='Bridge':
                continue
            for (px,py),lines in bores.items():
                if abs(x-px)<8.25 and min(y,v)<py<max(y,v):
                    assert abs(x-u)<.1 and abs(v-y)<9, (plate,x,y,u,v)
                    lines.append(x)
        for centre_xy,lines in bores.items():
            assert len(lines)>25 and np.ptp(lines)>13, (plate,centre_xy,lines)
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
    assert len(objects) == 12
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
    pins = PINS[printer]
    cx,cy = CRADLE.get(printer,(90,90))
    verify_upright_roofs(folder, plates)
    verify_fork_roofs(folder, plates, (cx,cy))
    clips = folder/f"plate_{plates['clips']}.gcode"
    verify_clip_brims(folder,clips,plates,pins)
    for x,y in pins:
        verify_pin(clips,x,y)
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


def fork_pad(mesh, role):
    """One band through the pin and all three finger roots, in print axes."""
    # The centre of the middle bore gives the datum even on a diagonal mini plate.
    centres = np.array([xy for _,xy,*_ in bore_roofs(mesh)])
    origin = mesh.bounds.mean(0)
    centre = centres.mean(0) - origin[:2]
    sign = 1 if role.endswith(('-antenna','-short')) else -1
    depth = mesh.extents[2]
    if role.startswith('Side-'):
        # The sideways elbow levels out at the post. Follow the entire swept
        # profile to the outer face rather than rotating a narrow band.
        angle = int(role.split('-')[1])
        profile = np.array(joint.finger_profile(angle,90,sign))
        span = min(np.ptp(profile[:,1])+4,mesh.extents[1]-49)
        centre[1] = sign*(mesh.extents[1]-span)/2
        tilt = 0
    else:
        span = joint.DEPTH+8
        tilt = -sign*int(role.split('-')[2])
    return [*centre,0], [2*joint.END+6,span,depth+1], tilt


def reinforce_joints(project, models, printer='h2s'):
    """Solidify the case sockets, feet and pinned joints without filling the spans."""
    from uuid import uuid4
    core = '{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
    prod = '{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
    ET.register_namespace('',core[1:-1])
    ET.register_namespace('p',prod[1:-1])
    temp = project.with_suffix('.tmp')
    with ZipFile(project) as src, ZipFile(temp,'w',ZIP_DEFLATED) as dst:
        process = json.loads(src.read('Metadata/project_settings.config'))
        doc = ET.fromstring(src.read('3D/3dmodel.model'))
        config = ET.fromstring(src.read('Metadata/model_settings.config'))
        settings = {obj.get('id'):obj for obj in config.findall('object')}
        objects = {obj.get('id'):obj for obj in doc.findall('.//{*}object')}
        uid = max(map(int, objects))+1
        edits = {}
        for (file,mesh),item in zip(models,doc.findall('.//{*}item'),strict=True):
            role = file.stem.split('-',2)[2]
            shell = role in ('B14','B16')
            panel = role in plan.PANELS
            if not shell and not panel and not role.startswith(('Side-', 'Rear-exit-')):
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
            # upright is X0, Z28.72 at the foot and Y99 against the bed.
            # Undo a diagonal bed turn to locate the latch pads, then turn
            # the modifier boxes and their centres about the same bed origin.
            turn = MINI_TURNS.get(role,0) if printer == 'mini' else 0
            rotation = tm.transformations.rotation_matrix(np.deg2rad(turn),[0,0,1])
            local = (mesh.vertices-mesh.bounds.mean(axis=0)) @ rotation[:3,:3]
            width, height, depth = np.ptp(local,axis=0)
            offset = (local.min(axis=0)+local.max(axis=0))/2
            # Use solid skins locally. Retain the two perimeters around the
            # bores so the bridge strands can reach the opposite shoulder.
            # 350 layers cover the 67.5 mm sideways fork and the fine cradle
            # layers. A 100-layer skin leaves a sparse core in the elbow.
            solid = dict(wall_loops='2',top_shell_layers='350')
            if panel:
                # One strip per rail across both lugs. Include the arch,
                # 7 mm into the rail, and 6 mm of runout past each outer lug.
                mid = -44 if role == 'FIT0600' else -15.25
                zones = [([mid,side*68,12-depth/2], [2*cradle.HALF+12,28,25],
                          'Solid lugs',solid) for side in (-1,1)]
            elif shell:
                # The bridge tracks shift the centre of the shell bounds to X -15.
                # Span the full heel, both retaining lips and the adjacent wall.
                # Match the case's perimeters so Studio can carry them
                # across modifier edges without extra starts on the flat side.
                # Solid skins fill the socket; above Z51 Y-directed bridges
                # span the short head pocket.
                zones = []
                overrides = {m.get('key'):m.get('value') for m in settings[oid].findall('metadata')}
                walls = overrides.get('wall_loops',process['wall_loops'])
                # Retain the former 90-layer reinforcement at the two
                # mounting tracks, without making the entire rim solid.
                for side in (-1,1):
                    zones.append(([-45.5,side*37.5,35-depth/2], [18,36,70],
                                  'Track reinforcement',dict(top_shell_layers='90')))
                for station in CENTRES:
                    for side in (-1,1):
                        x,y=15+side*station,side*81.5
                        zones.append(([x,y,28-depth/2], [24,16,46], 'Solid socket',
                                      dict(wall_loops=walls,top_shell_layers='350')))
                        zones.append(([x,y,60.5-depth/2], [24,16,19], 'Socket roof',
                                      dict(wall_loops='2',top_shell_layers='100',bridge_angle='90')))
            else:
                # One continuous zone per foot through the solid post and
                # dovetail, including its head 17 mm above the print bed.
                zones = [(offset + [(x-width/2)*sign, (24-height/2)*sign, 9.5-depth/2],
                          [22,50,20], 'Solid foot', dict(top_shell_layers='100'))
                         for x in FOOT_OFFSETS]
            zones = [(rotation[:3,:3] @ pad,size,name,fill,rotation)
                     for pad,size,name,fill in zones]
            if not (panel or shell):
                # The fork centre is already in the turned print axes.
                pad,size,tilt = fork_pad(mesh,role)
                axes = tm.transformations.rotation_matrix(np.deg2rad(turn+tilt),[0,0,1])
                zones.append((pad,size,'Solid fork',solid,axes))
            for pad,size,name,fill,axes in zones:
                centre = pivot + pad
                cube = tm.creation.box(extents=size, transform=axes)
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
                for key,value in dict(name=name,
                                      matrix=' '.join(map(str,matrix.flat)), **fill).items():
                    ET.SubElement(part,'metadata',key=key,value=value)
                uid+=1
            edits[entry]=data
        uprights = len(plan.MINI_UPRIGHTS) if printer=='mini' else 2*len(plan.UPRIGHTS)
        assert len(edits)==2+uprights+len(set(plan.PANELS) & plan.PROJECTS[printer].keys())
        edits.update({'3D/3dmodel.model':doc,'Metadata/model_settings.config':config})
        for key in src.namelist():
            dst.writestr(key,ET.tostring(edits[key],encoding='utf-8',xml_declaration=True)
                         if key in edits else src.read(key))
    temp.replace(project)
