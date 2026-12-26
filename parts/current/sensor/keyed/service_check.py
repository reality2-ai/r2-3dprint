"""Lid access on the clipped case with every solar key still installed."""
from check import b, c, fittings, move, panel_transform, parts, tm, v

LIFT = 8
TRAVEL = 150


def parked_lead(angle, heading):
    # Illustrative service loop held beside the USB end during withdrawal.
    # Keep the gland and the panel's bonded junction fixed.
    tip = tm.transform_points([[120,0,-12],[120,0,20],[68,0,20]],
                              panel_transform(angle, heading))
    return b.lead([(*c.SOLAR,0), (*c.SOLAR,-38), (100,-5,-36),
                   (119,-110,15), (119,-110,100), (119,-110,113), *tip], 3.2)


def verify(board):
    p = parts(board,legacy=True)
    fixed = {k:m for k,m in p.items() if not k.startswith('Clip') and k != 'Lid'}
    fixed.update(v.holder(board))
    fixed.update({f'port{i}': m for i, m in enumerate(fittings(board))})
    # Allow the 4 mm tube to rebound from the 3.2 mm groove.
    fixed['tube'] = move(p['Seal'],0,0,.8)
    # First release the detents. Check the full outward path of each clip
    # against hardware outside the seal. Clip flex and finger reach are manual.
    for i, s in enumerate([1,-1]):
        for j in range(4):
            clip = p[f'Clip{i}{j}']
            axis = [0,s*15,0] if j == 3 else [s*15,0,0]
            sweep = tm.util.concatenate([clip, move(clip,*axis)]).convex_hull
            for k,m in fixed.items():
                if k not in ('Case', 'Seal', 'tube'):
                    b.clear(sweep,m,'clip release vs '+k)
    lid = p['Lid']
    for dz in [0,.25,.5,1,2,3,4,5,6,7,LIFT]:
        for k,m in fixed.items():
            if k != 'tube':
                b.clear(move(lid,0,0,dz),m,'lifting vs '+k)
    lo, hi = move(lid,0,0,LIFT).bounds.copy()
    hi[0] += TRAVEL
    # Enclose every intermediate pose, including swept corners. Allow
    # 0.5 mm extra on all sides for handling and print tolerances.
    swept = b.box(hi-lo+1,(lo+hi)/2)
    for k,m in fixed.items():
        b.clear(swept,m,'lid travel vs '+k)
    assert lo[0]+TRAVEL > p['Carrier'].bounds[1,0]
    assert lo[2] > 70.6+1
    for a in (15,25,45):
        for h in (-90,0,90):
            cable = parked_lead(a,h)
            b.clear(swept,cable,'lid vs loose lead')
            for k,m in parts(board,a,h,legacy=True).items():
                if k.startswith(('Frame','Rail','Riser','Keeper','Shoe','Key','Carrier')):
                    b.clear(swept,m,'withdrawal vs '+k)
                    b.clear(cable,m,f'lead vs {k} {a} {h}')
    print(board, 'clips, lift and continuous forward lid clearance passed')


if __name__ == '__main__':
    for name in ('B14','B16'):
        verify(name)
