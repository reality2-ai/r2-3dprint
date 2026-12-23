"""Sample assembly off the bridge. Dimensions in mm. Prescribed flex, no force model."""
from study import (cradle,rot,b, tm, np, move, v, panel_transform, parts, model,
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


def slide_checks(base):
    for df in (False, True):
        frame = base['DFFrame' if df else 'Frame']
        sample = cradle.rail_sample(df)
        for part in (frame,sample,base['Stop']):
            assert part.body_count==1 and part.is_volume
        travel = 310 if df else 245
        for label,part in cradle.panel(df).items():
            # Envelope along the complete high-end insertion path. The cable
            # is fed through the open underside before fitting the cradle.
            sweep = strut(part,move(part,-travel,0,0))
            # The test coupon is open at both ends. Pass the entire
            # panel through, including the junction box and all eyelets.
            through = strut(move(part,-travel,0,0),move(part,travel,0,0))
            for dy in (0,-.5,.5):
                b.clear(move(through,0,dy,0),sample,'test channel '+label)
                b.clear(move(sweep,0,dy,0),frame,'insertion '+label)
            b.clear(part,base['Stop'],'stop '+label)
        # First uplift contact on the centred rigid model. FIT0600 is
        # stopped by the eyelets before the thin sheet reaches the lip.
        part = cradle.panel(df)['Eye-85.5_67.5' if df else 'PV']
        lower,upper = (.60,.66) if df else (1.00,1.05)
        b.clear(move(part,0,0,lower),frame,'free vertical travel')
        assert b.overlap(move(part,0,0,upper),frame) > .0005, 'upper lip'
        sheet = base['Sheet' if df else 'P105']
        b.blocked(move(sheet,2,0,0),frame,'downhill stops')
        b.blocked(move(sheet,-2,0,0),base['Stop'],'uphill key')
        for delta in [(0,2,0),(0,-2,0),(0,0,3),(0,0,-1)]:
            b.blocked(move(sheet,*delta),frame,'sheet capture')
        b.blocked(move(base['Stop'],0,0,1),frame,'key tips')
        b.blocked(move(base['Stop'],0,0,-1),frame,'key head')
        for side in (-1,1):
            head = move(joint.prism(-132,-37.3,joint.octagon(7,3.6,1.6)),0,side*joint.PITCH,joint.Z_PIN)
            b.clear(frame,move(head,0,-.4*side,.2),'pin head and flared seat')
        # Test the printed short stop with imposed squeeze at the barbs.
        squeezed = base['Stop'].copy()
        _,y,z = squeezed.vertices.T
        t = np.clip((cradle.ROOT-z)/(17+cradle.ROOT),0,1)
        y[:] -= np.sign(y)*1.15*t*t*(1.5-.5*t)
        assert squeezed.is_volume
        for height in range(46):
            b.clear(move(squeezed,0,0,height),frame,'short stop insertion')
    assert cradle.panel(False)['Junction'].bounds[0,2] - cradle.POST >= 1


def check():
    p = parts('B16')
    fixed = {k:m for k,m in fixtures('B16',p).items()
             if not k.startswith(('release','front','back','brace'))}
    # Slide the uprights on with both external whips unscrewed. The
    # 37 mm antenna elbows foul the holders during the sideways approach.
    # Leave both panel fittings in place. Check axial installation of each
    # whip next, then keep both in all pin and cradle approach checks.
    whips = ('port1','port3')  # LoRa and Wi-Fi in B16 fittings order
    shells = [p['Case'],parts('B14')['Case']]
    base = dict(base_items(p))
    slide_checks(base)
    closed = squeeze(1.15)
    for a,d,pair in model(p):
        print(a,d,flush=True)
        transform = panel_transform(a,d)
        inv = np.linalg.inv(transform)
        frames = (base['Frame'],base['DFFrame'])
        for i,h in enumerate(pair):
            s = 1-2*i
            # Existing bottom latches are held clear for entry.
            cuts = [b.box([8.8,5,13],[x*s,86.5*s,53]) for x in [-47.65,28.35]]
            body = tm.boolean.difference([h,*cuts])
            # Isolate the socket stops with the springs released. Opposite
            # hands prevent both feet moving together in either X direction.
            for shell in shells:
                b.clear(move(body,s,0,0),shell,'released slide')
                b.blocked(move(body,-s,0,0),shell,'opposite hard stop')
            for dx,dy in [(8.25,y) for y in range(11,0,-1)]+[(x,0) for x in np.linspace(8.25,0,12)]:
                loose = move(body,s*dx,s*dy,0)
                for name,part in fixed.items():
                    if name not in whips:
                        b.clear(loose,part,'side entry vs '+name)
            if i == 0:
                for name in whips:
                    # Only the coaxial base can pass through the holder.
                    # The elbow and shaft remain entirely outboard.
                    limit = h.bounds[1,1]+1
                    inner = tm.boolean.intersection([fixed[name],cradle.block(-40,40,75,limit,0,230)])
                    assert inner.is_volume and inner.bounds[0,1]+25 > limit
                    b.clear(strut(inner,move(inner,0,25,0)),h,'whip attachment '+name)
            bearing = h.copy().apply_transform(inv)
            # Last 25 mm of engagement are perpendicular to the cradle.
            for dz in (0,.5,1,4,8,12,15,17,22,25):
                for frame in frames: b.clear(move(frame,0,0,dz), bearing, 'base insertion')
            seated = base['Pin'+str(i)]
            for sign in [-1,1]:
                b.blocked(move(seated,sign,0,0),bearing,'keeper shoulder')
            # Pin enters from the high end on the outward pair. Access required
            # behind the case before hanging it from the bridge.
            tip = move(closed,0,s*joint.PITCH,joint.Z_PIN)
            for dx in (0,-.5,-1,-3,-6,-10,-16,-20,-24,-32,-40,-50,-60,-70,-80,-90):
                sliding = move(tip,dx,0,0)
                for part in (bearing,*frames):
                    b.clear(sliding,part,'pin travel')
            sweep = place(strut(seated,move(seated,-90,0,0)),a,d)
            for k,m in fixed.items():
                b.clear(sweep,m,'pin access '+k)
        # An extended diagonal approach can hit the tall LoRa antenna.
        # Lower vertically first, then engage the fingers along their axis.
        for frame in (*frames,base['P105'],base['Sheet'],base['Outlet'],
                      base['Stop'],cradle.lowered(cradle.p105.junction())):
            entry = place(move(frame,0,0,25),a,d)
            for rise in (1,4,10,18,30,45,60,80,100,130,160):
                dropping = move(entry,0,0,rise)
                for part in (*pair,*fixed.values()):
                    b.clear(dropping,part,'vertical approach')
            for dz in (0,3,10,17,21,25):
                dropping = place(move(frame,0,0,dz),a,d)
                for name,part in fixed.items():
                    b.clear(dropping,part,'frame entry vs '+name)


if __name__ == '__main__':
    check()
