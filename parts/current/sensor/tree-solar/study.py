"""Clipped H2S solar support. All dimensions in mm, Z up, +X outboard."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
KEYED = HERE.parent / 'keyed'
sys.path.insert(0, str(KEYED))
from check import b, c, v, parts, rot, move, tm, np, fittings, panel_transform as original_pose, p105
from antenna_clip import fitted, mount_check
from cable_clip import fitted as cable_guide
import joint
from limbs import roots
from service_check import LIFT
import cradle

TRAVEL = 300  # Clear the larger panel and its entire outlet.

# Height at the centre of the cradle, measured from the case bottom.
# Outward slopes use rear lid withdrawal. Sideways slopes keep the
# downhill fork above the antenna window and allow either lid exit.
HEIGHT = {15: (119,125), 25: (135,145), 45: (185,155)}


def panel_transform(a,d):
    result=original_pose(a,d)
    result[2,3]=HEIGHT[a][int(bool(d))]
    return result


def cable_tip(points, a, d):
    return tm.transform_points(np.array(points)-[0,0,cradle.DROP[False]], panel_transform(a,d))


def panel_cable(a,d,solar):
    tip = cable_tip([[120,0,0],[120,0,20],[68,0,20]],a,d)
    return b.lead([(*solar,0),(*solar,-30),(*solar,-45),(52,57,-45),(128,25,-25),
                   (128,0,34),*tip],p105.CABLE_OD)


def parked_lead(a,d):
    tip = cable_tip([[149,0,-2],[120,0,-3],[120,0,20],[68,0,20]],a,d)
    return b.lead([(*c.SOLAR,0),(*c.SOLAR,-38),(100,-5,-36),
                  (119,-110,15),(119,-110,100),(157,-110,103),*tip],3.2)


def crop(mesh, size, centre):
    return tm.boolean.intersection([mesh, b.box(size, centre)])


def strut(start, end):
    return tm.util.concatenate([start, end]).convex_hull


def local(mesh):
    return mesh.copy().apply_transform(np.linalg.inv(panel_transform(25, 0)))


def place(mesh, angle, direction):
    return mesh.copy().apply_transform(panel_transform(angle, direction))


def fixtures(board, p):
    fixed = {k: m for k, m in p.items() if k in ('Case', 'Lid') or k.startswith('Clip')}
    fixed.update({f'port{i}': m for i, m in enumerate(fittings(board))})
    fixed['brace'] = fitted()
    lo, hi = move(p['Lid'], 0, 0, LIFT).bounds.copy()
    for sign in (1,-1):
        fixed['back' if sign<0 else 'front'] = b.box(
            hi-lo+1+[TRAVEL,0,0], (lo+hi)/2+[sign*TRAVEL/2,0,0])
    for i, side in enumerate([1, -1]):
        for j in range(4):
            clip = p[f'Clip{i}{j}']
            delta = [0, 15*side, 0] if j == 3 else [15*side, 0, 0]
            fixed[f'release{i}{j}'] = strut(clip, move(clip, *delta))
    return fixed


def base_items(p):
    yield 'Frame', cradle.cradle(False)
    yield 'DFFrame', cradle.cradle(True)
    for i,s in enumerate([1,-1]):
        yield 'Pin'+str(i), move(joint.pin(),0,s*joint.PITCH,joint.Z_PIN)
    yield 'P105', cradle.lowered(b.box([223,148,3.6], [18,0,23.8]))
    yield from cradle.panel(True).items()


def model(p):
    foot = roots(p['Shoe0'])
    broad = roots(p['Shoe0'], wide=True)
    for angle in (15, 25, 45):
        for direction in (0, 90):
            base = broad if angle == 45 and direction else foot
            holders = [joint.holder(base,angle,direction,s,panel_transform(angle,direction)) for s in (1,-1)]
            yield angle, direction, holders
            if direction:
                yield angle, -90, [rot(h, 180) for h in reversed(holders)]


def check_windows(holder,side,expected):
    """Check the actual through holes, including the rolled brace face."""
    flat=rot(holder,90,0)
    solid=b.md.Manifold(b.md.Mesh(flat.vertices.astype('float32'),flat.faces.astype('uint32')))
    for y in (89.01,94,98.99):
        section=solid.slice(side*y).mirror((0,1))
        filled=section
        holes=[]
        for loop in section.to_polygons():
            area=.5*np.sum(loop[:,0]*np.roll(loop[:,1],-1)-loop[:,1]*np.roll(loop[:,0],-1))
            if area<0:
                hole=b.md.CrossSection([loop[::-1]])
                holes.append(hole)
                filled+=hole
        assert len(holes)==expected,('window count',side,y,len(holes),expected)
        if not holes:continue
        holes.sort(key=lambda h:h.bounds()[0])
        bounds=np.array([h.bounds() for h in holes])
        np.testing.assert_allclose(bounds[0,2:]-bounds[0,:2],bounds[1,2:]-bounds[1,:2],atol=.01)
        assert abs(holes[0].area()-holes[1].area())<.02
        assert bounds[1,0]-bounds[0,2]>=13.99
        for hole in holes:
            assert (hole.offset(9.99,quality=96)-filled).area()<.01,('window edge stock',side,y)


def check():
    boards = {board: parts(board) for board in ['B16','B14']}
    p = boards['B16']
    both = {board: fixtures(board, q) for board,q in boards.items()}
    for board,items in both.items():
        # The bed bevel must meet both M10 track roots on layer one.
        for sign in (-1,1):
            b.filled(items['Case'],b.box([.35,39.8,.18],[-51.95,34.5*sign,.1]),
                     board+' continuous track foot')
        for path in ('back','front'):
            sweep=items[path]
            for k,m in items.items():
                if k.startswith('port') or k in ('Case','brace'):
                    b.clear(sweep,m,k+' vs '+path)
            b.clear(sweep,move(boards[board]['Seal'],0,0,.8),'relaxed seal')
            for name in b.PLATES:
                plate=tm.load_mesh(b.STL/'shared'/(name+'.stl'))
                b.clear(sweep,b.bracket_mesh({name:plate},name),name)
    base = dict(base_items(p))
    guide = cable_guide()
    for a, d, pair in model(p):
        rear = d == 0
        fixed = {name:{k:m for k,m in items.items() if not (rear and k=='front')}
                 for name,items in both.items()}
        print(a, d, 'rear' if rear else 'front', 'pair cm³', round(sum(h.volume for h in pair)/1000), flush=True)
        top = {k:place(m,a,d)
               for k,m in base.items()}
        top['Junction'] = place(cradle.lowered(p105.junction()),a,d)
        top['lead'] = panel_cable(a,d,c.SOLAR)
        top['parked'] = parked_lead(a,d)
        # With the lid going back the lead can stay at the front.
        b.clear(top['lead'],fixed['B16']['back'],'rear withdrawal vs lead')
        mount_check(fitted(),pair[0],snug=True)
        mount_check(rot(guide,180),rot(pair[1],180))
        for i,holder in enumerate(pair):
            # The outward 15° and low sideways forks have no spare web.
            expected=2 if (a>=25 if not d else (i==1 if d>0 else i==0)) else 0
            check_windows(holder,1 if i==0 else -1,expected)
            # Each solid 10 mm post continues into the broad dovetail.
            foot = rot(holder,180*i)
            # STL loses vertex identities. Coincident edges must still make
            # one closed part, with no doubled-back fins along the rim.
            welded = tm.Trimesh(foot.vertices, foot.faces)
            assert welded.is_volume and welded.body_count == 1, (a,d,i)
            edges = welded.vertices[welded.face_adjacency_edges]
            fins = (welded.face_adjacency_angles > np.radians(145)) & (
                np.linalg.norm(edges[:,1]-edges[:,0],axis=1) > .1)
            assert not fins.any(), (a,d,i,edges[fins][:3])
            from dovetail import CENTRES
            for x in CENTRES:
                b.filled(foot,b.box([13.8,9.8,18],[x,94,42]),'solid dovetail post')
                b.filled(foot,b.box([13.8,2.5,24],[x,83.4,42]),'broad dovetail head')
            b.clear(foot,b.box([8,.5,1.5],[0,98.7,86.8]),'brace entrance arch')
            b.filled(foot,b.box([8,4,1],[0,91.5,86.55]),'brace ceiling')
            b.clear(foot,cradle.block(-21,21,89,99,60,67),'clear space below brace')
        b.clear(*pair, 'holders')
        # Clearance beyond the actual raised lid, for both cradles and
        # the conservative outlet envelope on the longer panel.
        lifted = p['Lid'].bounds[1,2]+LIFT
        for k in ('Frame','DFFrame','Outlet'):
            height = top[k]
            if rear:
                height = crop(height,[500,400,500],[-186,0,0])
            assert height.is_empty or height.bounds[0,2]-lifted >= 2, (a,d,k)
        if rear:
            # Front clips pull out horizontally under the descending rails.
            # Allow 2 mm normal to the panel throughout the 15 mm pull.
            normal = panel_transform(a,d)[:3,2]
            for items in fixed.values():
                for j in range(3):
                    limit = (items[f'release0{j}'].vertices @ normal).max()
                    for k in ('Frame','DFFrame'):
                        assert (top[k].vertices @ normal).min()-limit >= 2, (a,k,j)
        for i,h in enumerate(pair):
            for label,m in top.items():
                b.clear(h,m,f'holder {i} vs {label}')
            for board,items in fixed.items():
                for k,m in items.items():
                    b.clear(h,m,f'holder {i} vs {board} {k}')
                for step in (-1,1):
                    side = 1 if h.vertices[:,1].mean()>0 else -1
                    if step == -side:
                        b.blocked(move(h,step,0,0),items['Case'],'dovetail closed stop')
                    else:
                        b.clear(move(h,step,0,0),items['Case'],'independent foot can withdraw')
                        for frame in ('Frame','DFFrame'):
                            b.blocked(move(h,step,0,0),top[frame],'cradle blocks reverse slide')
                    b.blocked(move(h,0,step*.6,0),items['Case'],'foot splay')
                    for axis in np.eye(3):
                        offset = panel_transform(a,d)[:3,:3] @ (axis*step)
                        for frame in ('Frame','DFFrame'):
                            assert any(b.overlap(move(h,*offset),top[k]) > .01
                                       for k in (frame,'Pin'+str(i))), (a,d,i,offset)
        for board,items in fixed.items():
            for label,m in top.items():
                if label == 'lead':  # move the loose lead aside for service
                    continue
                for k,n in items.items():
                    b.clear(m,n,label+' vs '+k)
        for k in ['Frame','DFFrame']:
            if k=='Frame':
                for route in ('lead','parked'):
                    b.clear(top[k], top[route], route)
            for j in ['Pin0','Pin1']:
                b.clear(top[k],top[j],k+' vs '+j)


if __name__ == '__main__':
    check()
