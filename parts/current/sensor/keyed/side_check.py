"""Test transverse mounting of the common riser pair on both keyed shells."""
from check import panel_transform, panel_fit, panel_cable
from check import b, c, rot, move, np, parts, p105, fittings
from upper_check import check_upper


def check_pair(angle, heading):
    check_upper(angle, heading)
    for board in ('B14','B16'):
        p=parts(board,angle,heading,legacy=True)
        deck=p['Carrier']
        stationary={k:m for k,m in p.items() if not k.startswith(('Riser','Frame','Keeper','Rail'))}
        stationary.update({f'port {i}':m for i,m in enumerate(fittings(board))})
        cable=panel_cable(angle,heading,c.SOLAR)
        panel=panel_fit(p105.rim(),angle,heading)
        junction=panel_fit(p105.junction(),angle,heading)
        # Slide the empty frame along the inclined heads, from the low end.
        # Leave the removable whips off during that step. The fitted sockets
        # stay on the shell and the rails still enter from the logo end.
        whips={'port 1','port 3'} if board=='B16' else {'port 1'}
        for label,n in [('panel',panel),('junction',junction),*p.items()]:
            if label=='Frame':
                delta=panel_transform(angle,heading)[:3,1]*np.sign(heading)*140
            elif label.startswith('Keeper'):
                delta=np.array([np.sign(n.centroid[0])*35,0,0])
            elif label.startswith('Rail') or label in ('panel','junction'):
                delta=np.array([230,0,0])
            else:
                continue
            swept=n.bounds.copy()
            swept[0]+=np.minimum(delta,0)
            swept[1]+=np.maximum(delta,0)
            for k,m in stationary.items():
                b.clear(n,m,label+' seated vs '+k)
                if label=='Frame' and heading>0 and k in whips:continue
                if np.any(swept[1]<m.bounds[0]) or np.any(swept[0]>m.bounds[1]):
                    continue
                for d in np.linspace(0,1,30):
                    b.clear(move(n,*(delta*d)),m,label+' slide past '+k)
        for k,m in stationary.items():
            b.clear(cable,m,'cable vs '+k)
        for i in range(2):
            beam=rot(p[f'Riser{i}'],-heading)
            for dx in [-1,1]:
                b.blocked(rot(move(beam,dx,0,0),heading),deck,'foot stop')
            b.blocked(move(p[f'Riser{i}'],0,0,1.3),deck,'foot capture')
            # Approximate tip deflection under end load. Only the lower
            # cantilever projects beyond x=52 at this height.
            for lift in np.linspace(0,2.2,12):
                released=beam.copy()
                x,_,z=released.vertices.T
                t=np.clip((x-52)/22,0,1)
                z[:]+=np.where(z<105,lift*t*t*(1.5-.5*t),0)
                b.clear(rot(released,heading),deck,'foot release')
            for k,m in stationary.items():
                b.clear(p[f'Riser{i}'],m,'foot vs '+k)
                for dx in [0,.5,1,3,5,10,20,35,50,75,100,125,145,170]:
                    b.clear(rot(move(released,dx,0,0),heading),m,'foot travel vs '+k)
        print(board,angle,heading,'foot, lead and fitting checks passed',flush=True)


if __name__=='__main__':
    for angle in (15,25,45):
        for heading in (-90,90):
            check_pair(angle,heading)
