"""Clearance and withdrawal checks in panel coordinates, in millimetres."""
from itertools import combinations
from check import b, c, move, np, parts, p105, tm, v

def local_parts(angle):
    inv=np.linalg.inv(p105.transform(angle,0))
    return {k:m.apply_transform(inv) for k,m in parts('B16',angle).items()
            if k.startswith(('Rail','Frame','Riser','Keeper'))}

def check_upper(angle):
    p=local_parts(angle)
    frame=p['Frame']
    for (a,m),(d,n) in combinations(p.items(),2):
        b.clear(m,n,a+' vs '+d)
    rail_pair=tm.util.concatenate([p['Rail0'],p['Rail1']])
    # Preserve the working panel and both end-stop allowances.
    for panel,dx,dy,dz in [
          (p105.rim(),1,.95,.8),
          (move(p105.rounded(224,149,12.7,22,26.1),*p105.CENTRE,0),.5,.45,.30)]:
        b.clear(panel,rail_pair,'panel clearance')
        for sign in [1,-1]:
            for axis,limit in [([sign,0,0],dx),([0,sign,0],dy),([0,0,1],dz)]:
                b.clear(move(panel,*(np.array(axis)*(limit-.02))),rail_pair,'panel travel')
                assert b.overlap(move(panel,*(np.array(axis)*(limit+.02))),rail_pair)>.001
    for i,s in enumerate([1,-1]):
        rail,beam,clip=[p[k+str(i)] for k in ['Rail','Riser','Keeper']]
        x=18+24*s
        y=70.5*s
        b.clear(move(rail,0,-s*.25,0),panel,'large panel at inward limit')
        for sign in [-1,1]:
            b.blocked(move(rail,sign,0,0),frame,'rail end lock')
            b.blocked(move(frame,sign,0,0),beam,'riser catch')
            b.blocked(move(clip,sign,0,0),frame,'keeper end stop')
            b.blocked(move(clip,0,sign,0),frame,'keeper side stop')
            b.blocked(move(rail,0,0,.55*sign),frame,'rail hook')
        b.blocked(move(frame,0,0,1),beam,'head dovetail')
        b.clear(move(frame,0,0,.4),beam,'riser head travel')
        # Release the riser before adding the keeper. Check the same tab
        # with the clip fitted to ensure the bottom jaw blocks release.
        cutter=b.box([23,13,16],[-80,y,1.5])
        tip=tm.boolean.intersection([beam,cutter])
        assert tip.volume>300
        def depress(d):
            t=tm.transformations.rotation_matrix(1.5*d/31,[0,-1,0],[-74,y,-1.65])
            t[2,3]-=d
            return tip.copy().apply_transform(t)
        for d in np.linspace(0,2.3,12):
            b.clear(depress(d),frame,'riser release')
        b.blocked(depress(1.),clip,'keeper under riser paddle')
        head=v.without(beam,cutter)
        for d in [0,.5,1,3,10,30,50,80,110,140]:
            b.clear(move(frame,d,0,0),head,'frame insertion')
            b.clear(move(frame,d,0,0),depress(2.3),'retracted riser')
        # Slide the C clip onto the rear edge before fitting the panel.
        # Lift just the flexible top arm until the lug reaches its pocket.
        free=clip.copy()
        u,_,z=free.vertices.T
        z[:]+=np.where(z>10.9,1.5*np.clip((u+90.45)/20,0,1)**2,0)
        for d in [0,.4,1,3,6,9,12,15,18,21,25,30]:
            b.clear(move(free,-d,0,0),frame,'keeper insertion')
            b.clear(move(free,-d,0,0),beam,'keeper underside')
        # Once the rail is on, the upper arm cannot release by lifting.
        b.blocked(free,rail,'rail above keeper')
        # The rail tongue retracts outwards. The longer hook carries lift.
        slug=b.box([7.8,8,4.1],[x,s*88.5,11.55])
        lug=tm.boolean.intersection([rail,slug])
        assert lug.volume>100
        for d in np.linspace(0,2.25,10):
            b.clear(move(lug,0,s*d,0),frame,'lug withdrawal')
        released=tm.util.concatenate([v.without(rail,slug),move(lug,0,s*2.25,0)])
        for d in [0,.5,2,5,10,20,35,50,70,90,115,140,170,205]:
            sliding=move(released,d,0,0)
            for label,mesh in [('frame',frame),('keeper',clip),('riser',beam)]:
                b.clear(sliding,mesh,'rail travel by '+label)
    cable=p105.cable(angle,0,c.SOLAR).apply_transform(np.linalg.inv(p105.transform(angle,0)))
    for name,m in p.items(): b.clear(m,cable,name+' vs solar cable')
    print(angle,'degree riser, keeper, rail, cable and panel checks passed',flush=True)

if __name__=='__main__':
    for angle in [25,15,35]:check_upper(angle)
