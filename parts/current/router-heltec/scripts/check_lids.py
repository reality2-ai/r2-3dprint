"""Check both bed-oriented router lids against the modelled hardware datums."""
from pathlib import Path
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
        outlined = suffix == '-outline'
        top = 2.8
        # Test the plug centre and just inside the four corners of its relief.
        # At 0.2 mm per layer the bridge starts after layer 15 and gets six layers.
        for x in (97.05, 110.97, 124.9):
            for y in (96.75, 104.7, 112.65):
                expect_ray(faces, (x, y), [3.0, 4.2])
        # A narrow land just outside the pocket must still start on the bed.
        for xy in ((96.8, 104.7), (125.1, 104.7), (110, 96.5), (110, 112.9)):
            expect_ray(faces, xy, [0, 4.2])
        for xy in ((53, 12), (53, 24), (53, 47.5), (53, 91.1)):
            expect_ray(faces, xy, [0, top if outlined else 1.2])
        # Sample the engraved contour at the roots and at both outer leaves.
        for xy in ((56, 20), (13.02, 50.5), (92.99, 50.5)):
            expect_ray(faces, xy, [0, top-0.4 if outlined else 1.2])
        if outlined:
            # Across the uppermost leaf, check both edges of the 0.8 mm groove.
            for y,height in ((91.2,top),(91.3,top-.4),(92,top-.4),(92.1,top)):
                expect_ray(faces, (53,y), [0,height])
        for x in (48.8,65.5,82.2):
            for y in (95.2,104.7,114.2):
                expect_ray(faces, (x,y), [])
        print(f'{name}: USB pocket, roof, tree and display sections passed')


def check_hardware():
    """Check all exported lids, against the installed hardware."""
    import json
    import subprocess
    import tempfile
    import trimesh
    from build import SCAD
    with tempfile.TemporaryDirectory() as temp:
        scene = Path(temp)/'envelopes.scad'
        scene.write_text('use <'+str(ROOT/'src/router_heltec_case.scad')+'>\n'
                         'hardware(); cable_envelopes();\n')
        output = Path(temp)/'envelopes.stl'
        result = subprocess.run([SCAD,'-o',str(output),str(scene)],capture_output=True,text=True)
        if result.returncode or 'ERROR:' in result.stderr:
            raise RuntimeError(result.stdout+result.stderr)
        hardware = trimesh.load(output)
        report = {'status':'CAD clearance only; physical fit and bridge sag require a print trial',
                  'lid_hardware_overlap_mm3':{}}
        for suffix in ('','-outline'):
            name = 'router-heltec-lid'+suffix
            lid = trimesh.load(ROOT/'stl'/(name+'.stl')).apply_translation([0,0,32])
            overlap = max(0,float(trimesh.boolean.intersection([lid,hardware],engine='manifold').volume))
            assert overlap<.001,(name,overlap)
            report['lid_hardware_overlap_mm3'][name] = overlap
        (ROOT/'test/lid-hardware-validation.json').write_text(json.dumps(report,indent=2)+'\n')
        print('Both lid meshes clear modelled hardware and cables.')


if __name__ == '__main__':
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hardware',action='store_true',help='also check actual meshes; requires trimesh and manifold3d')
    args = parser.parse_args()
    main()
    if args.hardware:check_hardware()
