"""Sample assembly off the bridge. Dimensions in mm. Prescribed flex, no force model."""
from study import (b, tm, np, move, v, panel_transform, parts, model,
                   fixtures, base_items, place, joint, strut)


def squeeze(amount):
    # Sample finger bending between the round slot root and each barb.
    pin = joint.pin()
    sections = []
    for lo,hi in zip([-43,16,21,26,31,36,38],[16,21,26,31,36,38,44]):
        part = tm.boolean.intersection([pin,b.box([hi-lo,16,10],[(lo+hi)/2,0,0])])
        x,y,_ = part.vertices.T
        t = np.clip((x-15)/22,0,1)
        y[:] -= amount*np.sign(y)*t*t*(1.5-.5*t)
        assert part.is_volume
        sections.append(part)
    return tm.util.concatenate(sections)


def rail_checks(base):
    frame = base['Frame']
    for name in ('Rail0','Rail1','DF0','DF1'):
        s = 1 if name.endswith('0') else -1
        rail = base[name]
        b.clear(rail,frame,name)
        for sign in [-1,1]:
            b.blocked(move(rail,sign,0,0),frame,'end catch')
            b.blocked(move(rail,0,0,sign*.55),frame,'panel hook')
        cut = b.box([7.8,8,4.1],[18+24*s,s*88.5,11.55])
        lug = tm.boolean.intersection([rail,cut])
        assert lug.volume > 100
        released = tm.util.concatenate([v.without(rail,cut), move(lug,0,s*2.25,0)])
        for dx in (0,.5,2,5,10,20,35,50,70,90,115,140,170,205):
            b.clear(move(released,dx,0,0),frame,'rail entry')


def check():
    p = parts('B16')
    fixed = {k:m for k,m in fixtures('B16',p).items()
             if not k.startswith(('release','lid out','brace'))}
    base = dict(base_items(p))
    rail_checks(base)
    closed = squeeze(1.15)
    for a,d,pair in model(p):
        print(a,d,flush=True)
        transform = panel_transform(a,d)
        inv = np.linalg.inv(transform)
        frame = base['Frame']
        for i,h in enumerate(pair):
            s = 1-2*i
            # Existing bottom latches are held clear for entry.
            cuts = [b.box([8.8,5,13],[x*s,86.5*s,53]) for x in [-47.65,28.35]]
            body = tm.boolean.difference([h,*cuts])
            for dx,dy in [(8.25,y) for y in range(11,0,-1)]+[(x,0) for x in np.linspace(8.25,0,12)]:
                loose = move(body,s*dx,s*dy,0)
                for name,part in fixed.items():
                    b.clear(loose,part,'side entry vs '+name)
            bearing = h.copy().apply_transform(inv)
            # Bring the empty frame straight down, normal to its own face.
            for dz in (0,.5,1,4,8,12,15,17,22,30,50,80):
                b.clear(move(frame,0,0,dz), bearing, 'base insertion')
            seated = base['Pin'+str(i)]
            for sign in [-1,1]:
                b.blocked(move(seated,sign,0,0),bearing,'keeper shoulder')
            # Pin enters from the high end on the outward pair. Access required
            # behind the case before hanging it from the bridge.
            tip = move(closed,0,s*joint.PITCH,joint.Z_PIN)
            for dx in (0,-.5,-1,-3,-6,-10,-16,-20,-24,-32,-40,-50,-60,-70,-80,-90):
                sliding = move(tip,dx,0,0)
                for part in (bearing,frame):
                    b.clear(sliding,part,'pin travel')
            sweep = place(strut(seated,move(seated,-90,0,0)),a,d)
            for k,m in fixed.items():
                b.clear(sweep,m,'pin access '+k)
        for dz in (0,3,10,17,30,50,80):
            dropping = place(move(frame,0,0,dz),a,d)
            for name,part in fixed.items():
                b.clear(dropping,part,'frame entry vs '+name)


if __name__ == '__main__':
    check()
