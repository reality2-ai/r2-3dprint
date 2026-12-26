"""H2S ASA bench fixture and lower assembly. Never replace the integral kits."""
from check import ARCHIVE, UPGRADES, HERE, QUICK, read, b, move, tm
from pathlib import Path
import os, tempfile, subprocess, shutil
import h2s, h2s_plates as hp

def support(case, ends):
    # A single sacrificial line at the entry side gives the horizontal
    # roof a second bank to bridge to. Remove the web after printing.
    webs = [b.box([.55,3.4,17.6],[(x-.325)*s,86.75*s,42.5])
            for x in [-32.75,43.25] for s in ends]
    return tm.boolean.union([case,*webs])

def crop(mesh,x1,x2,y1,y2,z1,z2):
    box=b.box([x2-x1,y2-y1,z2-z1],[(x1+x2)/2,(y1+y2)/2,(z1+z2)/2])
    return tm.boolean.intersection([mesh,box])

def fixture(tmp):
    case=read('B16',legacy=True)
    sockets=[crop(case,x-5.25,x+5.25,76.4,89,25,62) for x in [-38,38]]
    base=b.box([94,22,2],[0,81,24])
    sample=tm.boolean.union([base,*sockets])
    # Preserve the case roof and the blind slide stops in the coupon.
    other=read('B14',legacy=True)
    for x,part in zip([-38,38],sockets):
        b.filled(other,part,'both receiver patterns')
    sample=move(support(sample,[1]),0,0,-23)
    section=crop(read('deck'),-53,53,78.5,89,-1,15)
    for name,mesh in [('sockets',sample),('carrier-edge',section)]:
        assert mesh.is_volume and mesh.body_count==1 and abs(mesh.bounds[0,2])<.001
        mesh.export(tmp/(name+'.stl'))

def check_forks(gcode,items):
    """Check inner and outer spring boundaries on every layer of every key."""
    for stem,cx,cy,turn in items:
        if stem.name not in ('original','key'):
            continue
        assert turn==0
        half_gap=1.4 if stem.name=='original' else .85
        wall={}
        # Mid-shaft, away from the release bevel and the root.
        cut=cy+3.425
        for z,k,x,y,u,w in h2s.extrusions(gcode,.2,4):
            if k!='Outer wall' or not min(y,w)<=cut<max(y,w):
                continue
            offset=x+(u-x)*(cut-y)/(w-y)-cx
            if abs(offset)<5:
                wall.setdefault(z,[]).append(offset)
        assert len(wall)==20, (stem, len(wall))
        for z,bounds in wall.items():
            assert len(bounds)==4,(stem,z,bounds)
            left,slot_l,slot_r,right=sorted(bounds)
            assert 3.45<-left<3.9 and 3.45<right<3.9
            assert half_gap+.1<-slot_l<half_gap+.55 and half_gap+.1<slot_r<half_gap+.55


def build(tmp,full=False,standard=True,mount_only=False):
    profiles=Path(subprocess.check_output(['flatpak','info','--show-location',h2s.APP],text=True).strip())/'files/share/BambuStudio/profiles/BBL'
    def plate(name,items,out=ARCHIVE):
        if not standard:
            out=ARCHIVE/'heavy'
        out.mkdir(parents=True,exist_ok=True)
        hp.PLATES[name]=[(str(path),x,y,a) for path,x,y,a in items]
        profile='keyed-outline' if name in hp.CASES else 'keyed-standard'
        rows=hp.build(tmp,name,profiles,False,profile_override=profile if standard else None)
        check_forks(tmp/name/'plate_1.gcode',items)
        shutil.copyfile(tmp/name/(name+'.3mf'), out/(name+'.3mf'))
        return rows
    side=HERE/'stl/side'
    key=HERE/'stl/key'
    if standard:
        plate('Keyed-tall-sides-H2S',[(side,110,160,0),(side,230,160,0)],out=UPGRADES)
    if standard and not mount_only:
        # One complete lock, cut at its real station. The two keys are
        # interchangeable. The narrow fork gap identifies the stiffer one.
        from check import parts, rot, RISE
        p=parts('B16',legacy=True)
        jaw=crop(move(p['Shoe0'],0,0,-RISE),12,32,79,100,76,97)
        edge=crop(move(p['Carrier'],0,0,-RISE),12,32,78.5,89,81,95)
        move(rot(jaw,-90,0),0,0,99).export(tmp/'guide.stl')
        move(edge,0,0,-82).export(tmp/'ridge.stl')
        subprocess.run([os.environ.get('OPENSCAD','openscad'),'--hardwarnings','--export-format',
                        'binstl','-o',tmp/'original.stl','-D','model="reference"',HERE/'mount.scad'],check=True)
        plate('Key-comparison-H2S',[(tmp/'guide',112,160,0),(tmp/'ridge',154,160,0),
                                     (tmp/'original',194,160,0),(key,232,160,0)])
    fixture(tmp)
    test='Keyed-fit-H2S'
    plate(test,[(side,111,152,0),(tmp/'sockets',236,124,0),(tmp/'carrier-edge',236,162,0),
                (key,210,201,0),(key,252,201,0)])
    # Check that the two removable roof supports and the keys are sliced.
    gcode=tmp/test/'plate_1.gcode'
    paths=list(h2s.extrusions(gcode,.2,39))
    for x in (203,279):
        layers={z for z,k,_,_,u,w in paths if abs(u-x)<.45 and 127<w<132 and 11.2<=z<27.8}
        assert len(layers)>=82,(x,len(layers))
    if full or mount_only:
        plate('Keyed-mount-H2S',[(HERE/'stl/deck',99,130,90),
             (side,260,72,0),(side,260,168,0),
             *[(key,91+42*i,256,0) for i in range(4)]])
        if mount_only: return
        for board in ['B14','B16']:
            name='Keyed-'+board+'-shell-H2S'
            hp.CASES[name]=(board,'lid-outline')
            support(read(board,legacy=True),[-1,1]).export(tmp/(board+'.stl'))
            plate(name,[(tmp/board,*hp.BASE,0),(QUICK/'stl/lid',*hp.LID,0),
                  *[(QUICK/'clip-test/ribbed',105+43*i,y,0) for i in range(4) for y in [34,286]]])

if __name__=='__main__':
    import sys
    with tempfile.TemporaryDirectory(dir=Path.home()/'.cache') as folder:
        build(Path(folder),'--full' in sys.argv,'--heavy' not in sys.argv,'--mount' in sys.argv)
