"""Small fit trial of one lid spring and one rail tongue in their print poses."""
from pathlib import Path
import shutil, tempfile, subprocess
from verify import HOME, build, move, rot, tm, b, p105, np
import h2s, h2s_plates as hp


def samples(folder):
    fixed=build('B16')
    untilt=np.linalg.inv(p105.transform(25,0))
    # Trim together in assembly coordinates and keep the entire flexure root.
    pieces=[
        ('rim','Case',[32,40,25],[55,-48,62.5],0),
        ('lid-end','Lid',[32,40,25],[55,-48,62.5],180),
        ('panel-rail','Rail0',[52,32,36],[32,83,16],-90),
        ('frame-edge','Frame',[52,32,36],[32,83,16],180)]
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
            ('rim',110,154),('lid-end',158,154),('panel-rail',227,130),('frame-edge',227,182)]]
        hp.build(folder,name,profiles,False)
        shutil.copyfile(folder/name/(name+'.3mf'),HOME/(name+'.3mf'))
