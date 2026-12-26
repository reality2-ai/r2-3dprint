"""Clearance and withdrawal checks in panel coordinates, in millimetres."""
from itertools import combinations
from check import panel_transform, panel_cable
from check import b, c, move, np, parts, p105, tm, v, rot

def local_parts(angle,heading=0):
    inv=np.linalg.inv(panel_transform(angle,heading))
    return {k:m.apply_transform(inv) for k,m in parts('B16',angle,heading,legacy=True).items()
            if k.startswith(('Rail','Frame','Riser','Keeper'))}

def check_upper(angle,heading=0):
    p=local_parts(angle,heading)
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
        rail=p[f'Rail{i}']
        # In riser coordinates the upper dovetail runs along X in every pose.
        beam=rot(p[f'Riser{i}'],-heading)
        clip=rot(p[f'Keeper{i}'],-heading)
        seat=rot(frame,-heading)
        x=18+24*s
        y=70.5*s
        b.clear(move(rail,0,-s*.25,0),panel,'large panel at inward limit')
        for sign in [-1,1]:
            b.blocked(move(rail,sign,0,0),frame,'rail end lock')
            b.blocked(move(seat,sign,0,0),beam,'riser catch')
            b.blocked(move(clip,sign,0,0),seat,'keeper end stop')
            b.blocked(move(clip,0,sign,0),seat,'keeper side stop')
            b.blocked(move(rail,0,0,.55*sign),frame,'rail hook')
        b.blocked(move(seat,0,0,1),beam,'head dovetail')
        b.clear(move(seat,0,0,.4),beam,'riser head travel')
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
            b.clear(depress(d),seat,'riser release')
        b.blocked(depress(1.),clip,'keeper under riser paddle')
        head=v.without(beam,cutter)
        for d in [0,.5,1,3,10,30,50,80,110,140]:
            b.clear(move(seat,d,0,0),head,'frame insertion')
            b.clear(move(seat,d,0,0),depress(2.3),'retracted riser')
        # Both keepers slide onto X ends. For the outward setting, start
        # a little lower to pass the step under the thick end of the tab.
        flip=180 if s*heading<0 else 0
        free=rot(p[f'Keeper{i}'],flip)
        u,_,z=free.vertices.T
        z[:]+=np.where(z>10.9,1.5*np.clip((u+90.45)/20,0,1)**2,0)
        free=rot(free,flip)
        for d in np.r_[0,.4,1,3,6,9,12,15,np.arange(16,18.5,.125),19,22,25,30,35]:
            drop=0 if heading else 1.6*np.clip((d-16.6)/1.3,0,1)
            sliding=move(free,d if flip else -d,0,-drop)
            b.clear(sliding,frame,'keeper insertion')
            b.clear(sliding,p[f'Riser{i}'],'keeper underside')
        b.blocked(free,rail_pair,'rail above keeper')
        # The rail tongue retracts outwards. The longer hook carries lift.
        slug=b.box([7.8,8,4.1],[x,s*88.5,11.55])
        lug=tm.boolean.intersection([rail,slug])
        assert lug.volume>100
        for d in np.linspace(0,2.25,10):
            b.clear(move(lug,0,s*d,0),frame,'lug withdrawal')
        released=tm.util.concatenate([v.without(rail,slug),move(lug,0,s*2.25,0)])
        for d in [0,.5,2,5,10,20,35,50,70,90,115,140,170,205]:
            sliding=move(released,d,0,0)
            for label,mesh in p.items():
                if label.startswith('Rail'):continue
                b.clear(sliding,mesh,'rail travel by '+label)
    cable=panel_cable(angle,heading,c.SOLAR).apply_transform(np.linalg.inv(panel_transform(angle,heading)))
    for name,m in p.items(): b.clear(m,cable,name+' vs solar cable')
    print(angle,heading,'degree riser, keeper, rail, cable and panel checks passed',flush=True)

if __name__=='__main__':
    for angle in [25,15,45]:check_upper(angle)
