"""Build the four B14 conversion inserts, check both R16 bases and slice the H2S plates."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
import trimesh as tm

import build as b
import h2s
import compact

OUT = b.STL / 'case'


def placed(part, x, distance=0):
    # Print Z goes into the box. The flange seats on the exterior at the common service face.
    return b.end_axis(part.copy(), x, 18.5, 1, -compact.SERVICE_FACE - 1.6 - distance)


def wifi_placed(part, distance=0):
    # The flange is 1.6 mm above the bed, seated at the antenna face.
    return b.end_axis(part.copy(), compact.WIFI_X, compact.PORT, -1, compact.RADIO_FACE + 1.6 + distance)


def check_wifi(part):
    assert part.is_volume and part.body_count == 1 and part.is_watertight
    np.testing.assert_allclose(part.bounds, [[-7.8,-7.8,0],[7.8,7.8,3.6]], atol=.002)
    slot = tm.boolean.difference([b.cylinder(9.94, 1.21, 1.8), b.cylinder(7.66, 1, 4)])
    b.clear(part, slot, 'Wi-Fi sealant channel')
    b.filled(part, b.cylinder(10.9, .5, 1.19), 'Wi-Fi channel floor')
    b.filled(part, b.cylinder(5.1, .01, 3.59), 'Wi-Fi closed stem')
    b.clear(wifi_placed(part), b.cylinder(6.1, -1, 73, 0,81.5), 'lid driver')
    b.clear(wifi_placed(part), b.end_axis(b.cylinder(24, 64, 125),20,compact.PORT), 'LoRa')
    for base in (*compact.BASES, 'antenna-test'):
        wall = tm.load_mesh(compact.compact_path(base))
        if base == 'antenna-test':
            wall.apply_transform(np.diag([1,-1,1,1]))
            wall.apply_translation([compact.WIFI_X,78,compact.RIM-36])
        for distance in (0, .1, .5, 1.5, 3, 10):
            b.clear(wall, wifi_placed(part,distance), base+' Wi-Fi approach')
        b.blocked(wall, wifi_placed(part,-.1), base+' Wi-Fi seat stop')
        turned = part.copy().apply_transform(tm.transformations.rotation_matrix(np.pi/6,[0,0,1]))
        b.clear(wall, wifi_placed(turned), base+' Wi-Fi round seat')
        b.filled(wall, wifi_placed(slot, -.61), base+' Wi-Fi continuous sealing land')
    print('Wi-Fi blank passed both bases, antenna sample, round seat, stop, seal, LoRa and driver access')


def check(folder):
    parts = {}
    for name in h2s.B14_PARTS:
        if name == 'b14-wifi-blank':
            check_wifi(tm.load_mesh(folder / (name + '.stl')))
            continue
        x = -18.5 if name == 'b14-rj45-blank' else 18.5
        m = tm.load_mesh(folder / (name + '.stl'))
        assert m.is_volume and m.body_count == 1 and m.is_watertight, name
        r = 14.4 if x < 0 else 11.2
        adapter = name == 'b14-usb-m8'
        height = 4.4 if adapter else 4
        np.testing.assert_allclose(m.bounds, [[-r,-r,0],[r,r,height]], atol=.002)
        # Check the sealant reservoir is open to the face but closed at its floor.
        channel = tm.boolean.difference([b.cylinder(2*r-1.9, 1.21, 1.7),
                                         b.cylinder(2*r-4.9, 1, 2)])
        b.clear(m, channel, name+' sealant channel')
        b.filled(m, b.cylinder(2*r-.9, .5, 1.19) if not adapter else
                 tm.boolean.difference([b.cylinder(2*r-.9, .5, 1.19), b.cylinder(12,0,2)]),
                 name+' flange floor')
        if not adapter:
            b.filled(m, b.cylinder(12 if x < 0 else 10, .01, 3.99), name+' closed centre')
        parts[name] = (m, x)

    m = parts['b14-usb-m8'][0]
    b.clear(m, b.cylinder(8.38, -1, 6), 'M8 bore')
    b.clear(m, b.hex_prism(11, -2, 1), 'M8 hex fit')
    b.blocked(m, b.hex_prism(11, 0, 1, angle=0), 'M8 anti-rotation')
    b.clear(m, b.cylinder(16, 4.4, 8.4), 'M8 inner nut')
    small = placed(m, 18.5)
    large = placed(parts['b14-rj45-blank'][0], -18.5)
    b.clear(large, small, 'insert separation')
    for base in ['base','base-four','port-test']:
        wall = tm.load_mesh(OUT / (base+'.stl'))
        if base == 'port-test':
            wall.apply_translation([0,-compact.SERVICE_FACE,0])
        for name, (part,x) in parts.items():
            for distance in (0, .5, 1.5, 3, 10):
                b.clear(wall, placed(part,x,distance), base+' insertion '+name)
            b.blocked(wall, placed(part,x,-.1), name+' flange stop')
            wrong = part.copy().apply_transform(tm.transformations.rotation_matrix(np.pi,[0,0,1]))
            if x < 0:
                b.blocked(wall, placed(wrong,x), name+' D key')
            else:
                b.clear(wall, placed(wrong,x), name+' round USB seat')
            b.clear(placed(part,x), b.cylinder(6.1, -2, 73, 0,-81.5), 'lid driver')
        # Match the existing trial hardware, including the external coupling.
        for gauge in (b.cylinder(16,4.4,8.4), b.cylinder(8,-8,15),
                      b.cylinder(24,-45,0)):
            test = placed(gauge,18.5)
            for obstacle in (wall,small,large):
                b.clear(obstacle, test, base+' M8 access')
        print(base, 'passed both blanks, USB reducer, flange stops, flats and M8 access')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true')
    parser.add_argument('--slice', action='store_true', help='Also slice both H2S ASA projects')
    args = parser.parse_args()
    with TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        work = Path(tmp)
        mesh = OUT if args.check_only else work
        if not args.check_only:
            for name in h2s.B14_PARTS:
                subprocess.run([os.getenv('OPENSCAD','openscad'), '--hardwarnings',
                                '--export-format','binstl','-D',f'part="{name}"',
                                '-o',mesh/(name+'.stl'),b.ROOT/'src/sensor_box.scad'], check=True)
        check(mesh)
        if args.slice:
            app = subprocess.check_output(['flatpak','info','--show-location',h2s.APP], text=True)
            profiles = Path(app.strip())/'files/share/BambuStudio/profiles/BBL'
            for name in h2s.B14_PLATES:
                job = work / name
                h2s.write_project(job,profiles,mesh,name,args.check_only)
                h2s.verify(job/(name+'.3mf'),mesh,profiles)
                print(h2s.inspect_slice(job,name))
        if not args.check_only:
            for name in h2s.B14_PARTS:
                shutil.copyfile(mesh/(name+'.stl'),OUT/(name+'.stl'))
            if args.slice:
                for name in h2s.B14_PLATES:
                    shutil.copyfile(work/name/(name+'.3mf'),h2s.project_path(name))


if __name__ == '__main__':
    main()
