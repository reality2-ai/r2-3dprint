"""Five-piece solar support study. All dimensions in mm, Z up, +X outboard."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
KEYED = HERE.parents[1] / 'current/sensor/keyed'
sys.path.insert(0, str(KEYED))
from check import b, c, v, parts, rot, move, tm, np, fittings, panel_transform, panel_cable
from antenna_clip import fitted
import joint
from fit0600 import rails
from service_check import LIFT, TRAVEL, parked_lead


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
    hi[0] += TRAVEL
    fixed['lid out'] = b.box(hi-lo+1, (lo+hi)/2)
    for i, side in enumerate([1, -1]):
        for j in range(4):
            clip = p[f'Clip{i}{j}']
            delta = [0, 15*side, 0] if j == 3 else [15*side, 0, 0]
            fixed[f'release{i}{j}'] = strut(clip, move(clip, *delta))
    return fixed


def base_items(p):
    yield 'Frame', joint.frame()
    for i,s in enumerate([1,-1]):
        yield 'Pin'+str(i), move(joint.pin(),0,s*joint.PITCH,joint.Z_PIN)
    for k in ['Rail0','Rail1']:
        yield k, local(p[k])
    yield 'P105', b.box([223,148,3.6], [18,0,23.8])
    yield 'FIT0600', b.box([280,150,2], [47,0,23.5])
    yield from zip(['DF0','DF1'], rails())


def model(p):
    foot = crop(p['Shoe0'], [120,40,86], [0,94,43])
    for angle in (15, 25, 45):
        for direction in (0, 90):
            holders = [joint.holder(foot,angle,direction,s,panel_transform(angle,direction)) for s in (1,-1)]
            yield angle, direction, holders
            if direction:
                yield angle, -90, [rot(h, 180) for h in reversed(holders)]


def check():
    boards = {board: parts(board) for board in ['B16','B14']}
    p = boards['B16']
    fixed = {board: fixtures(board, q) for board,q in boards.items()}
    base = dict(base_items(p))
    for a, d, pair in model(p):
        print(a, d, 'pair cm³', round(sum(h.volume for h in pair)/1000), flush=True)
        top = {k:place(m,a,d)
               for k,m in base.items()}
        top['lead'] = panel_cable(a,d,c.SOLAR)
        top['parked'] = parked_lead(a,d)
        b.clear(*pair, 'holders')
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
                        offset = panel_transform(a,d)[:3,:3] @ (axis*step)
                        assert any(b.overlap(move(h,*offset),top[k]) > .01 for k in ['Frame','Pin'+str(i)]), (a,d,i,offset)
        for board,items in fixed.items():
            for label,m in top.items():
                if label == 'lead':  # move the loose lead aside for service
                    continue
                for k,n in items.items():
                    b.clear(m,n,label+' vs '+k)
        for k in ['Rail0','Rail1','DF0','DF1','Frame']:
            for j in ['Pin0','Pin1']:
                b.clear(top[k],top[j],k+' vs '+j)


if __name__ == '__main__':
    check()
