"""Slice one example of each joint, cut from the checked assembly in print orientation."""
import tempfile, subprocess, shutil
from pathlib import Path
from verify import ARCHIVE, HOME, tm, build, b, rot, move
import h2s, h2s_plates as hp

def samples(folder):
    fixed,_=build('B16')
    pieces=[
        ('rim','Case',[30,26,25],[55,0,62.5],0),
        ('lid-end','Lid',[30,26,25],[55,0,62.5],180),
        ('lower-shoe','Shoe0',[14,20,11],[38,90,57.5],-90),
        ('socket','Case',[14,16,11],[38,88,57.5],0),
    ]
    for name,key,size,centre,angle in pieces:
        cut=tm.boolean.intersection([fixed[key],b.box(size,centre)])
        assert cut.is_volume and cut.body_count==1
        m=rot(cut,angle,0)
        move(m,0,0,-m.bounds[0,2]).export(folder/(name+'.stl'))

if __name__=='__main__':
    profiles=Path(subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True).strip())/'files/share/BambuStudio/profiles/BBL'
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        folder=Path(tmp)
        samples(folder)
        name='Quick-fit-H2S'
        hp.PLATES[name]=[(str((HOME/'stl' if stem in ('clasp','pin') else folder)/stem),x,y,0)
                         for y,row in [(135,['rim','lid-end','clasp']),(185,['socket','lower-shoe','pin'])]
                         for x,stem in zip([125,170,215],row)]
        hp.build(folder,name,profiles,False)
        shutil.copyfile(folder/name/(name+'.3mf'),ARCHIVE/(name+'.3mf'))
