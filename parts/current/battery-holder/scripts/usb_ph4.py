"""Build the B12/B14 USB base and the separate H2S fit and reprint plates."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SENSOR=ROOT.parent/'sensor'
sys.path.insert(0,str(SENSOR/'keyed'))
from check import b, move, rot, tm, np, parts
import h2s
import h2s_plates as hp

NAME='B12-B14-USB-holder-H2S'
STEM='battery-2-protected-two-part'
BASE=STEM+'-usb-base'


def validate(work):
    base=tm.load_mesh(work/(BASE+'.stl'))
    original=tm.load_mesh(ROOT/'stl'/(STEM+'-base.stl'))
    frame=move(rot(tm.load_mesh(ROOT/'stl'/(STEM+'-frame.stl')),180,0),0,41.5,20.7)
    for mesh in (base,tm.load_mesh(work/'ph4-sample.stl')):
        assert mesh.is_volume and mesh.body_count==1
    b.clear(frame,base,'seated frame')
    assert tm.boolean.difference([original,base]).volume < .05
    # Full-width solid root through the floor and relief beside the spring wall.
    root=b.box([7.18,1,3.18],[45,0,1.6])
    assert tm.boolean.difference([root,base]).volume < .001
    b.clear(base,b.box([7.18,1.13,11.9],[45,-.575,9.16]),'cradle flex relief')
    plug=b.box([6,4.5,10],[46,-4.65,8.4])
    contact=tm.boolean.intersection([plug,base])
    assert contact.volume>1 and np.ptp(contact.vertices[:,1])<.26
    assert contact.bounds[0,2] > 11.6
    wire=b.box([14,2.2,8],[36,-4.65,8.4])
    b.clear(base,wire,'wire exit')
    # A vertical lift can't move any part of the frame outside its XY
    # projection. Also reserve space for the snap leg to deflect by 1 mm.
    assert frame.bounds[0,1] >= -.701  # rounded release ridges
    assert min(-plug.bounds[1,1],-wire.bounds[1,1]) > 2
    added=tm.boolean.intersection([base,b.box([100,20,40],[30,-10,15])])
    # Allow rounding in the archived ASCII STL relative to binary output.
    assert abs(base.volume-original.volume-added.volume)<.05
    assert added.bounds[1,1]<.001 and added.bounds[0,0]>41
    assert added.bounds[1,2]<15.2
    b.clear(added,b.box([12,4,30],[30,-2,15]),'snap release')
    b.clear(wire,b.box([12,3,30],[30,-1.5,15]),'snap release wires')
    # Board origin at top left. +X of cradle faces the positive end.
    # Transform to KiCad X,Y and height from PCB, with 2 mm mounting pad.
    pocket=added
    lo,hi=pocket.bounds
    assert 57.55-hi[1]>=57.54 and 57.55-lo[1]<69.5
    assert 125.2-hi[0]>70 and 125.2-lo[0]<87 and lo[2]>=0
    enclosure=parts('B14')
    for item in (pocket,plug,wire):
        placed=move(rot(item,90),14.05,-56.7,44.3)
        for key in ['Case','Lid']:
            b.clear(placed,enclosure[key],key)
    print('Seated fit, wire exit, shell and lid clear. Nominal grip contact',contact.bounds)


def build(work):
    for part,name in [('base',BASE),('usb-sample','ph4-sample')]:
        subprocess.run([os.environ.get('OPENSCAD','openscad'),'--hardwarnings',
                        '--export-format','binstl','-D','usb_clip=true','-D',f'part="{part}"',
                        '-o',work/(name+'.stl'),ROOT/'src/two_part_cradle.scad'],check=True)
        # Weld sub-micron seams before Bambu rounds the bed coordinates.
        path=work/(name+'.stl')
        mesh=tm.load_mesh(path)
        volume=mesh.volume
        mesh.merge_vertices(digits_vertex=4)
        mesh.update_faces(mesh.nondegenerate_faces())
        mesh.remove_unreferenced_vertices()
        assert abs(mesh.volume-volume)<.001
        mesh.export(path)
    validate(work)
    loc=subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True)
    profiles=Path(loc.strip())/'files/share/BambuStudio/profiles/BBL'
    hp.PLATES['PH4 fit sample']=[(str(work/'ph4-sample'),170,160,0)]
    hp.PLATES['Two-cell base + PH4']=[(str(work/BASE),170,160,90)]
    hp.KITS[NAME]=['PH4 fit sample','Two-cell base + PH4']
    hp.build(work,NAME,profiles,False,profile_override='keyed-standard')
    shutil.copyfile(work/(BASE+'.stl'),ROOT/'stl'/(BASE+'.stl'))
    shutil.copyfile(work/NAME/(NAME+'.3mf'),SENSOR/'keyed/upgrades'/(NAME+'.3mf'))


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as folder:
        build(Path(folder))
