"""Curved-rail parts, layer ranges and toolpath checks for the H2S project."""
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

from study import b, tm, np, rot, joint, cradle, crop, model, parts, place, panel_transform
import h2s


def sample(holder):
    # Section of the tall sideways 25° holder. Trim back the plain ends and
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


def layouts():
    p = parts('B16')
    pairs = {(a,d,r):pair for a,d,r,pair in model(p) if d>=0}
    fork,lug = sample(pairs[25,90,False][1])
    pin = joint.pin()
    for (a,d,rear), pair in pairs.items():
        tag = 'Side' if d else ('Rear-exit' if rear else 'Outward')
        labels = ['short','tall'] if d else ['antenna','USB']
        yield f'{tag} {a} deg', [(f'{tag}-{a}-{label}',rot(h,-90*s,0),170-65*s,160)
                                for label,h,s in zip(labels,pair,[1,-1])]
    yield 'Test - panel channels', [
        ('P105-rail-test',cradle.rail_sample(False),130,160),
        ('FIT0600-rail-test',cradle.rail_sample(True),210,160)]
    for df in (False,True):
        panel = 'FIT0600' if df else 'P105'
        yield panel+' cradle and clips', [(panel,cradle.cradle(df),170,146),
            ('pin',pin,64,272),('pin',pin,176,272),('rear-stop',cradle.key(),282,272)]
    yield 'Test - pin and joint', [('fork',fork,170,110),('lugs',lug,170,165),('pin',pin,170,210)]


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


def fine_lips(project,models):
    # Bambu numbers layer ranges by one-based object order in the build.
    # 30 mm is removed from the bottom of the test pieces.
    ranges = ET.Element('objects')
    for i,(name,_) in enumerate(models,1):
        part = name.stem.split('-',2)[2]
        if part not in ('P105','FIT0600','P105-rail-test','FIT0600-rail-test'):
            continue
        start = 12 if part.endswith('-rail-test') else 42
        obj=ET.SubElement(ranges,'object',id=str(i))
        band=ET.SubElement(obj,'range',min_z=str(start),max_z=str(start+5.6))
        ET.SubElement(band,'option',opt_key='layer_height').text='0.08'
    assert len(ranges)==4
    with ZipFile(project,'a',compression=ZIP_DEFLATED) as archive:
        archive.writestr('Metadata/layer_config_ranges.xml',ET.tostring(ranges,encoding='utf-8',xml_declaration=True))


def verify_lip_paths(folder):
    # Check the inner edge on both rails, away from the end stops.
    # Each sliced row must overlap the one below with the 0.42 mm bead.
    for plate,x0,y0,df in ((14,205,146,False),(15,205,146,True),
                           (13,130,160,False),(13,210,160,True)):
        start = 12 if plate==13 else 42
        inner = {-1:{},1:{}}
        for z,kind,x,y,u,w in h2s.extrusions(folder/f'plate_{plate}.gcode',start,start+5.6):
            if kind not in ('Outer wall','Overhang wall') or not min(x,u)<=x0<max(x,u):
                continue
            pos = y+(w-y)*(x0-x)/(u-x)-y0
            if 67<abs(pos)<77:
                edge = inner[1 if pos>0 else -1]
                edge[z] = min(edge.get(z,99),abs(pos))
        for edge in inner.values():
            values = [edge[round(start+i*.08,2)] for i in range(1,71)]
            assert abs(values[0]-(75.76 if df else 75.16)) < .06
            assert abs(values[-1]-(70.01 if df else 68.91)) < .06
            assert max(abs(np.diff(values))) < .28, (plate,x0)


def verify_upright_roofs(folder):
    """Check all three bore roofs in each printed fork, including side slopes."""
    for plate in range(4,13):
        # Facets are from the final bed-oriented exports, in plate coordinates.
        files = sorted(folder.glob(f'{plate:02d}-??-*.stl'))
        assert len(files)==2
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


def verify_fork_roofs(folder):
    """The two cradles and joint coupon must bridge across the narrow crown."""
    # Pocket centres in the supplied bed orientations. First full layer
    # over the pocket is 0.20 above its 17 + 3.6 mm roof.
    for plate,cx,rows in [(14,154.75,(76,216)),(15,126,(76,216)),(16,170,(164.75,))]:
        paths = {cy:[] for cy in rows}
        for _,kind,x,y,u,v in h2s.extrusions(folder/f'plate_{plate}.gcode',20.8,20.8):
            if kind!='Bridge' or not min(x,u)<cx<max(x,u):
                continue
            for cy in rows:
                if abs(y-cy)<9:
                    assert abs(y-v)<.05 and abs(x-u)<7, (plate,x,y,u,v)
                    paths[cy].append(y)
        for cy,lines in paths.items():
            assert len(lines)>=35 and np.ptp(lines)>15, (plate,cy,lines)


def check_solar(folder):
    verify_upright_roofs(folder)
    verify_fork_roofs(folder)
    verify_pin(folder/'plate_16.gcode',170,210)
    for i in (14,15):
        for x in (64,176):
            verify_pin(folder/f'plate_{i}.gcode',x,272)
    verify_lip_paths(folder)
