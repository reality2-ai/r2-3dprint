"""Export and check a split solar entry and its 73 mm floor coupon."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
import trimesh as tm

import build as b
import compact as c

STL = b.COMPACT_STL / 'r16'
SOURCE = b.ROOT / 'src/solar_clip.scad'
TRIAL_JACKET = 3.2
TRIAL_PLUG = 12
PARTS = ('half','coupon','pair')


def name(part):
    return 'solar-clip-' + part


def halves(folder=STL):
    a = tm.load_mesh(folder / (name('half')+'.stl')).apply_translation([0,0,-7.2])
    return a, a.copy().apply_transform(tm.transformations.rotation_matrix(np.pi,[0,0,1]))


def check(folder):
    a,other = halves(folder)
    coupon = tm.load_mesh(folder / (name('coupon')+'.stl'))
    pair = tm.load_mesh(folder / (name('pair')+'.stl'))
    for m,count in ((a,1),(coupon,1),(pair,2)):
        assert m.is_volume and m.body_count==count
    np.testing.assert_allclose(pair.volume,2*a.volume,atol=.1)
    np.testing.assert_allclose(a.bounds[:,2],[-7.2,4.45],atol=.001)
    # A key projects across the split. Test the axial slide, not a radial press.
    for dz in np.arange(0,12.1,.5):
        b.clear(a,c.shift(other,-dz),'dovetail travel')
    shell = tm.load_mesh(STL/'base.stl').apply_translation([-c.SOLAR[0],-c.SOLAR[1],0])
    for floor in (coupon,shell):
        b.clear(floor,b.cylinder(TRIAL_PLUG,-8,5),'boot through empty floor')
        b.filled(floor,c.annulus(24.9,12.85,.001,1.999),'2 mm seat')
        for m in (a,other):
            b.clear(m,floor,'seated clip')
    for m in (a,other):
        b.clear(m,b.cylinder(TRIAL_JACKET,-10,9),'trial jacket')
        b.clear(m,b.cylinder(TRIAL_PLUG,6.3,30.4),'mated boot')
        # Service pockets stop short of the spring cavity. Check the
        # sacrificial web and both straight access paths up to the floor.
        y=7 if m.centroid[1]>0 else -7
        b.filled(m,b.box([2,1,.79],[0,y,-5.6]),'service web')
        for z,h in ((-7,1.99),(-2.6,5.19)):
            b.clear(m,b.box([2,1,h],[0,y,z]),'probe path')
        # A rigid insertion must catch. Only the two spring tips may cross
        # the bore. No prediction of printed strain or retention force.
        pressed=c.shift(m,-1)
        assert b.overlap(pressed,coupon)>.05
        catch=tm.boolean.intersection([pressed,coupon])
        assert np.abs(catch.vertices[:,0]).max()<2.01
    print('Clip fit, slide, retention geometry and plug passage passed')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only',action='store_true')
    parser.add_argument('--slice',action='store_true')
    args=parser.parse_args()
    with TemporaryDirectory(dir=Path.home() if args.slice else None) as tmp:
        work=Path(tmp)
        if args.check_only:
            check(STL)
        else:
            for key in PARTS:
                file=work/(name(key)+'.stl')
                subprocess.run([os.getenv('SCAD','openscad'),'--hardwarnings','-o',file,
                                '-D',f'part="{key}"',SOURCE],check=True)
                tm.load_mesh(file).export(file)
            check(work)
            for key in PARTS:
                shutil.copyfile(work/(name(key)+'.stl'),STL/(name(key)+'.stl'))
        if args.slice:
            import h2s
            location=subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
            profiles=Path(location.strip())/'files/share/BambuStudio/profiles/BBL'
            dest=b.ROOT/'print/h2s/r16'
            dest.mkdir(exist_ok=True)
            for key in ('pair','coupon'):
                n=name(key)
                project=work/n/(n+'.3mf')
                h2s.write_project(project.parent,profiles,STL,n,False)
                h2s.verify(project,STL,profiles)
                print(h2s.inspect_slice(project.parent,n))
                shutil.copyfile(project,dest/project.name)


if __name__=='__main__':
    main()
