"""Small latch samples and a separate two-shoe plate for existing cases."""
from pathlib import Path
import shutil, tempfile, subprocess
from verify import ARCHIVE, HOME, build, move, rot, tm, b, p105, np
import h2s, h2s_plates as hp


def samples(folder):
    fixed=build('B16')
    untilt=np.linalg.inv(p105.transform(25,0))
    # Trim together in assembly coordinates and keep the entire flexure root.
    pieces=[
        ('rim','Case',[32,40,25],[55,-48,62.5],0),
        ('lid-end','Lid',[32,40,25],[55,-48,62.5],180),
        ('panel-rail','Rail0',[92,32,36],[42,83,16],-90),
        ('frame-edge','Frame',[92,32,36],[42,83,16],180)]
    for name,key,size,centre,angle in pieces:
        solid=fixed[key]
        if key in ('Rail0','Frame'):
            solid.apply_transform(untilt)
        cut=tm.boolean.intersection([solid,b.box(size,centre)])
        assert cut.is_volume and cut.body_count==1
        m=rot(cut,angle,0)
        move(m,0,0,-m.bounds[0,2]).export(folder/(name+'.stl'))


if __name__=='__main__':
    profiles=Path(subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True).strip())/'files/share/BambuStudio/profiles/BBL'
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as tmp:
        folder=Path(tmp)
        samples(folder)
        name='Integral-fit-H2S'
        hp.PLATES[name]=[(str(folder/stem),x,y,0) for stem,x,y in [
            ('rim',110,154),('lid-end',158,154),('panel-rail',246,127),('frame-edge',246,187)]]
        shoes='Integral-shoes-H2S'
        hp.PLATES[shoes]=[(str(HOME/'stl'/'shoe'),x,160,0) for x in (108,232)]
        for project in (name,shoes):
            hp.build(folder,project,profiles,False)
            shutil.copyfile(folder/project/(project+'.3mf'),ARCHIVE/(project+'.3mf'))
