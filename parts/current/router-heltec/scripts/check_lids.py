"""Check both bed-oriented router lids against the modelled hardware datums."""
from build import ROOT, triangles

def vertical_hits(faces, x, y):
    """Intersect a vertical ray with exported triangles, not source primitives."""
    hits = []
    for a,b,c in faces:
        den = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-10:
            continue
        u = ((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den
        v = ((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den
        if min(u,v,1-u-v)>=-1e-7:
            hits.append(u*a[2]+v*b[2]+(1-u-v)*c[2])
    return sorted(set(round(z,4) for z in hits))


def expect_ray(faces, xy, expected):
    found = vertical_hits(faces, *xy)
    assert len(found)==len(expected) and all(abs(a-b)<0.002 for a,b in zip(found,expected)), (xy,found,expected)


def main():
    for suffix in ('', '-outline'):
        name = 'router-heltec-lid' + suffix
        faces = triangles(ROOT / 'stl' / (name + '.stl'))
        # Test the plug centre and just inside the four corners of its relief.
        # At 0.2 mm per layer the bridge starts after layer 10 and gets six layers.
        for x in (97.05, 108.97, 120.9):
            for y in (97.75, 104.7, 111.65):
                expect_ray(faces, (x, y), [2.0, 3.2])
        # A narrow land just outside the pocket must still start on the bed.
        for xy in ((96.8, 104.7), (121.1, 104.7), (108, 97.5), (108, 111.9)):
            expect_ray(faces, xy, [0, 3.2])
        for xy in ((53, 12), (53, 24), (53, 47.5), (53, 91.1)):
            expect_ray(faces, xy, [0, 2.4 if suffix == '-outline' else 1.2])
        # Sample the engraved contour at the roots and at both outer leaves.
        for xy in ((56, 20), (13.02, 50.5), (92.99, 50.5)):
            expect_ray(faces, xy, [0, 2.0 if suffix == '-outline' else 1.2])
        if suffix == '-outline':
            # Across the uppermost leaf, check both edges of the 0.8 mm groove.
            for y,top in ((91.2,2.4),(91.3,2),(92,2),(92.1,2.4)):
                expect_ray(faces, (53,y), [0,top])
        expect_ray(faces, (65.5, 104.7), [])
        print(f'{name}: USB pocket, roof, tree and display sections passed')


if __name__ == '__main__':
    main()
