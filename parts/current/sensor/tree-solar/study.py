"""Clipped H2S solar support. All dimensions in mm, Z up, +X outboard."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
KEYED = HERE.parent / 'keyed'
sys.path.insert(0, str(KEYED))
from check import b, c, v, parts, rot, move, tm, np, fittings, panel_transform as original_pose, p105
from antenna_clip import fitted, mount_check
import joint
from limbs import roots
from service_check import LIFT
import cradle

TRAVEL = 300  # Clear the larger panel and its entire outlet.

# Height at the centre of the cradle, measured from the case bottom.
# Outward limited by the FIT0600 runners / outlet during lid travel.
# Sideways must also keep the downhill fork above the antenna window.
HEIGHT = {15: (140.5,125), 25: (165,145), 45: (218.64,155)}
# Rear withdrawal clears the downhill rail with the lid level.
REAR_HEIGHT = {45:185, 15:119, 25:135}  # Plate order 10–12.


def panel_transform(a,d,rear=False):
    assert not rear or d==0
    result=original_pose(a,d)
    result[2,3]=REAR_HEIGHT[a] if rear else HEIGHT[a][int(bool(d))]
    return result


def panel_cable(a,d,solar,rear=False):
    lift = panel_transform(a,d,rear)[2,3]-p105.transform(a,d)[2,3]
    return p105.cable(a,d,solar,lift=lift)


def parked_lead(a,d,rear=False):
    tip = tm.transform_points([[149,0,-14],[120,0,-15],[120,0,20],[68,0,20]],panel_transform(a,d,rear))
    return b.lead([(*c.SOLAR,0),(*c.SOLAR,-38),(100,-5,-36),
                  (119,-110,15),(119,-110,100),(157,-110,103),*tip],3.2)


def crop(mesh, size, centre):
    return tm.boolean.intersection([mesh, b.box(size, centre)])


def strut(start, end):
    return tm.util.concatenate([start, end]).convex_hull


def local(mesh):
    return mesh.copy().apply_transform(np.linalg.inv(panel_transform(25, 0)))


def place(mesh, angle, direction, rear=False):
    return mesh.copy().apply_transform(panel_transform(angle, direction, rear))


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
    yield 'Stop', cradle.latch()
    for i,s in enumerate([1,-1]):
        yield 'Pin'+str(i), move(joint.pin(),0,s*joint.PITCH,joint.Z_PIN)
    yield 'P105', b.box([223,148,3.6], [18,0,23.8])
    yield from cradle.panel(True).items()


def model(p):
    foot = roots(crop(p['Shoe0'], [120,40,86], [0,94,43]))
    for angle in (15, 25, 45):
        for direction in (0, 90):
            holders = [joint.holder(foot,angle,direction,s,panel_transform(angle,direction)) for s in (1,-1)]
            yield angle, direction, False, holders
            if direction:
                yield angle, -90, False, [rot(h, 180) for h in reversed(holders)]
    for angle in REAR_HEIGHT:
        pose = panel_transform(angle,0,True)
        yield angle, 0, True, [joint.holder(foot,angle,0,s,pose) for s in (1,-1)]


def check():
    boards = {board: parts(board) for board in ['B16','B14']}
    p = boards['B16']
    both = {board: fixtures(board, q) for board,q in boards.items()}
    for board,items in both.items():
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
    for a, d, rear, pair in model(p):
        fixed = {name:{k:m for k,m in items.items() if not (rear and k=='front')}
                 for name,items in both.items()}
        print(a, d, 'rear' if rear else 'front', 'pair cm³', round(sum(h.volume for h in pair)/1000), flush=True)
        top = {k:place(m,a,d,rear)
               for k,m in base.items()}
        top['Junction'] = place(p105.junction(),a,d,rear)
        top['lead'] = panel_cable(a,d,c.SOLAR,rear)
        top['parked'] = parked_lead(a,d,rear)
        # With the lid going back the lead can stay at the front.
        b.clear(top['lead'],fixed['B16']['back'],'rear withdrawal vs lead')
        mount_check(fitted(),pair[0],snug=True)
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
            normal = panel_transform(a,d,rear)[:3,2]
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
                    b.blocked(move(h,step,0,0),items['Case'],'foot slide')
                    b.blocked(move(h,0,step*.6,0),items['Case'],'foot splay')
                    for axis in np.eye(3):
                        offset = panel_transform(a,d,rear)[:3,:3] @ (axis*step)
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
            b.clear(top[k],top['Stop'],k+' retainer')
            if k=='Frame':
                for route in ('lead','parked'):
                    b.clear(top[k], top[route], route)
            for j in ['Pin0','Pin1']:
                b.clear(top[k],top[j],k+' vs '+j)


if __name__ == '__main__':
    check()
