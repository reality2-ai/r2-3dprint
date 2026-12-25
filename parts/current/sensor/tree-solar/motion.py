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


def check_drop(df,frame,stops):
    width,thick,seat = (75,2,9.1) if df else (74,3.6,7)
    parts = cradle.panel(df)
    sheet = parts['Sheet' if df else 'PV']
    for name,part in parts.items():
        b.clear(part,frame,'seated '+name)
    for stop in stops:
        b.blocked(move(sheet,-2,0,0),stop,'straight reverse pull')
    b.blocked(move(sheet,2,0,0),frame,'original far end')

    # With the panel flat, the rails should prevent simply lifting it
    # over both stops. Test the supplied nominal panel envelopes only.
    assert any(b.overlap(move(m,0,0,cradle.STOP_HEIGHT),frame)>1 for m in parts.values())
    for side in (-1,1):
        # The stop and channel now share a level shelf with no undercut
        # through the side rail at either crossbar.
        floor = cradle.channel_floor(df)
        def section(x0,x1,y0,y1,z0,z1):
            return cradle.block(x0,x1,*sorted((side*y0,side*y1)),z0,z1)
        b.filled(frame,section(-103.99,-92.01,cradle.STOP_INNER+.01,55,-16.99,floor-.01),'full stop shelf')
        b.clear(frame,section(-103.99,-92.01,cradle.STOP_OUTER+3.01,55,floor+.01,floor+4),'flat channel entry')
        # Both 0.2 mm edge breaks follow the slope to its low end.
        low = seat+cradle.STOP_HEIGHT-cradle.STOP_TAPER
        for edge, inward in ((-104,1),(cradle.STOP_FACE,-1)):
            x = edge+.04*inward
            y = side*(cradle.STOP_OUTER-.5)
            b.clear(frame,b.box([.07,.6,.07],[x,y,low-.04]),'outer stop bevel')
            b.filled(frame,b.box([.2,.5,.2],[x+.1*inward,y,low-.35]),'stop below bevel')
        # The full seat shares the spine, including the innermost 5 mm.
        for lo,hi in cradle.saddles(df):
            b.filled(frame,section(lo+.01,hi-.01,49.01,60.99,4.49,floor-.01),'full-width hook')
            if lo>0:
                # Follow the FIT0600 end chamfer (z=x-188) past X170.
                brace = section(lo+.01,hi-.01,61,65,-10.3,4)
                if df and hi>170:
                    trim = cradle.rib([(170,-18),(200,-18),(200,12)],-90,90)
                    brace = tm.boolean.difference([brace,trim])
                b.filled(frame,brace,'deep forward brace')
        for window in cradle.windows(df):
            for x,sign in zip(window,(1,-1)):
                if abs(x)!=cradle.HALF:
                    a,bound=sorted((x,x+sign*2))
                    b.filled(frame,section(a,bound,60,63,-5,4),'curved hook root')
        for x in (-98,81):
            b.filled(frame,section(max(-103.99,x-6.9),x+6.9,49.01,54.1,-16.99,4.49),'intact side rail')
    for bow in (.5,1,1.5,2,2.5,3.2,4,cradle.BOW):
        check_path(sheet,parts,frame,stops,width,thick,seat,bow)


def check_path(sheet,parts,frame,stops,width,thick,seat,bow):
    # A prescribed circular bow across the width. The edges remain in
    # the channels. The same swept volume covers entry and withdrawal.
    radius,section = cradle.bow_section(width,thick,seat,bow)
    profile = [section(y,t) for t in (0,thick)
               for y in np.linspace(-width,width,151)[::1 if t==0 else -1]]
    bent = cradle.transverse(profile,sheet.bounds[0,0],sheet.bounds[1,0],1)
    # The rear edge must be able to settle behind both stops.
    b.clear(bent,frame,'spring down')
    sweep = cradle.transverse(profile,-420,sheet.bounds[1,0],1)
    if bow < cradle.BOW:
        for stop in stops:
            assert b.overlap(sweep,stop)>.01, ('unexpected passage',bow)
    sweeps = {'sheet':sweep}
    for name,m in parts.items():
        if name.startswith('Eye'):
            y = m.bounds[:,1].mean()
            moved = rot(move(m,0,-y,-seat),np.degrees(-y/radius),0)
            m = move(moved,0,*section(y,0))
        elif name in ('Junction','Outlet'):
            m = move(m,0,0,bow)
        else:
            continue
        b.clear(m,frame,'spring down '+name)
        if bow == cradle.BOW:
            sweeps[name] = strut(m,move(m,-320,0,0))
    if bow < cradle.BOW:
        return
    for offset in (-.5,0,.5):
        for name,m in sweeps.items():
            b.clear(move(m,0,offset,0),frame,'bowed travel '+name)
    # The curved sheet must clear the whole sloping crest at worst lateral play.
    y = np.linspace(cradle.STOP_INNER,cradle.STOP_OUTER,121)
    crest = np.linspace(cradle.STOP_HEIGHT,cradle.STOP_HEIGHT-cradle.STOP_TAPER,len(y))
    clearance = np.min(section(y+.6,0)[1]-seat-crest)
    assert clearance>.2
    print('Bow radius, conservative clearance over stops',round(radius,1),round(clearance,2))


def slide_checks(base):
    for df in (False, True):
        frame = base['DFFrame' if df else 'Frame']
        sample = cradle.rail_sample(df)
        for part in (frame,sample):
            assert part.body_count==1 and part.is_volume
        check_drop(df,frame,cradle.entrance_stops(df))
        b.filled(frame,cradle.block(-103.9,-92.1,-9.9,9.9,-16.9,-9.1),"solid crossbar")
        travel = 310 if df else 245
        for label,part in cradle.panel(df).items():
            # The test coupon is open at both ends. Pass the entire
            # panel through, including the junction box and all eyelets.
            through = strut(move(part,-travel,0,0),move(part,travel,0,0))
            for dy in (0,-.5,.5):
                b.clear(move(through,0,dy,0),sample,'test channel '+label)
        # First uplift contact on the centred rigid model. FIT0600 is
        # stopped by the eyelets before the thin sheet reaches the lip.
        part = cradle.panel(df)['Eye-85.5_67.5' if df else 'PV']
        # The local FIT0600 eyelet relief changes the nominal first contact
        # from about 0.63 to 0.69 mm; the retaining tip itself is unchanged.
        lower,upper = (.68,.72) if df else (1.00,1.05)
        b.clear(move(part,0,0,lower),frame,'free vertical travel')
        assert b.overlap(move(part,0,0,upper),frame) > .0005, 'upper lip'
        sheet = base['Sheet' if df else 'P105']
        for delta in [(0,2,0),(0,-2,0),(0,0,3),(0,0,-1)]:
            b.blocked(move(sheet,*delta),frame,'sheet capture')
        for side in (-1,1):
            head = move(joint.prism(-132,-37.3,joint.octagon(7,3.6,1.6)),0,side*joint.PITCH,joint.Z_PIN)
            b.clear(frame,move(head,0,-.4*side,.2),'pin head and flared seat')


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
    # Each arm must clear its partner even when both barbs are pinched.
    # Hold a 0.48 mm feeler down the centre, excluding the round nose.
    b.clear(closed,cradle.block(15.1,43.1,-.24,.24,-4,4),'pin squeeze gap')
    for side in (-1,1):
        band = sorted((side*1.11,side*3.89))
        b.filled(joint.pin(),cradle.block(15,24.75,*band,-1.99,1.99),'pin lug section')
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
                      cradle.lowered(cradle.p105.junction())):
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
