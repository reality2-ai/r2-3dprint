"""Check that the retired lid posts are gone and the rim locators print upward."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import tempfile

from build import ROOT, SCAD, inspect, triangles
from check_lids import expect_ray


def main(base=None):
    base = base or ROOT/'stl/router-heltec-base.stl'
    report = {'base': inspect(base)}
    faces = triangles(base)
    guides = [[6,6], [98,4], [134,138], [6,138]]
    undersides = [28,17.2,19.2,19.2]
    for xy,underside in zip(guides,undersides):
        # Floor, then clear air, then the shelf/clip pad and unchanged peg.
        # Three pegs also sit over existing clip pads, whose ramps stay intact.
        expect_ray(faces, xy, [0,2.4,underside,33])
    for xy in [[134,49], [6,76]]:
        expect_ray(faces, xy, [0,2.4])
    report['guide_centres_mm'] = guides
    report['clear_height_below_guide_centres_mm'] = [round(z-2.4,1) for z in undersides]
    report['retired_post_centres_clear'] = [[134,49], [6,76]]

    # Exclude the shelf roots embedded in the wall: only their exposed
    # undersides must meet the 45-degree printing constraint.
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder)/'supports.scad'
        output = Path(folder)/'supports.stl'
        source.write_text(f'use <{ROOT}/src/router_heltec_case.scad>\n'
            'difference() { lid_guide_supports();\n'
            'linear_extrude(32) difference() { outline(); offset(delta=-2.4) outline(); } }\n')
        # Binary STL avoids ASCII rounding of tiny facets at the rear corners.
        result = subprocess.run([SCAD, '--export-format', 'binstl', '-o', str(output), str(source)],
                                capture_output=True, text=True)
        if result.returncode or 'ERROR:' in result.stderr:
            raise RuntimeError(result.stdout+result.stderr)
        angles = []
        for a,b,c in triangles(output):
            u=[b[i]-a[i] for i in range(3)]
            v=[c[i]-a[i] for i in range(3)]
            n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
            if n[2] < -1e-6:
                angles.append(math.degrees(math.atan2(math.hypot(n[0],n[1]),-n[2])))
        assert angles and min(angles)>44.9, angles
    report['minimum_exposed_underside_angle_degrees'] = round(min(angles),3)
    report['limits'] = 'CAD clearance and printable slope checks; physical peg fit and strength remain untested.'
    (ROOT/'test/lid-guide-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Old lid posts removed; four unchanged locating pegs have sloped rim supports.',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=Path)
    main(parser.parse_args().base)
