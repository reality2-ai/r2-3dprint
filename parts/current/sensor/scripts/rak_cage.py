"""Build the removable Unify cage and check it against the existing bridge hardware."""
import argparse
import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import trimesh as tm

import build as b
import compact as c
import clamp

SRC = b.ROOT/'src/rak_cage.scad'
STL = b.ROOT/'stl/rak-cage.stl'
SEATS = [*b.corners(34.315,37),*b.corners(9,59.315)]
BOX_Z = 20
HEAD_SEAT = BOX_Z - 10
PROJECTION = 44.65  # Example only. The actual floor modification is not in RAK's STEP.


def rounded(width,length,r,z0,z1):
    return tm.convex.convex_hull(np.vstack([
        b.cylinder(2*r,z0,z1,x,y).vertices
        for x,y in b.corners(width/2-r,length/2-r)]))


def screw():
    # M3 x 16, through 10 mm of plastic, 2.6 mm setback, 3.4 mm nominal thread.
    socket = tm.creation.cylinder(radius=1.25/np.cos(np.pi/6),height=2,sections=6)
    head = tm.boolean.difference([b.cylinder(5.5,HEAD_SEAT-3,HEAD_SEAT),c.shift(socket,HEAD_SEAT-2.5)])
    return tm.boolean.union([head,b.cylinder(3,HEAD_SEAT,HEAD_SEAT+16)])


def check(cage, vendor=None):
    assert cage.is_volume and cage.body_count == 1
    np.testing.assert_allclose(cage.bounds,[[-91,-80,0],[55,80,62.6]],atol=.002)
    # Reuse the production plate, clamp, pin and release checks, without
    # substituting any new plate, bolt, keeper or clamp geometry.
    parts = {'base':cage}
    parts['welded-plate'] = tm.load_mesh(b.stl_path(b.STL, 'welded-plate'))
    c.check_head_lips(cage)
    clamp.check(parts, bases=('base',))
    pin = c.keeper_pin()
    for obstacle in (pin,*c.keeper_lock(),*c.split_pin_access(),b.end_axis(b.cylinder(6.5,-81,219),-82,c.LOCK_Z)):
        b.clear(cage,obstacle,'keeper and retainer clearance')
    b.blocked(c.shift(cage,1),pin,'keeper retained')
    for side in (-1,1):
        b.filled(cage,b.box([17,14,24],[-60.5,61.5*side,12]),'keeper root')
    # Check the entire vertical path, not just the lens in its final position.
    b.clear(cage,b.cylinder(79.96,-100,150),'centred radar pass-through')
    b.clear(cage,rounded(100.4,150.4,10.2,BOX_Z,100),'box and vertical installation')
    b.clear(cage,b.box([90,140,120],[0,0,BOX_Z+102.6]),'open solar face')
    for side in (-1,1):
        b.clear(cage,b.end_axis(b.cylinder(24,75,135),25,BOX_Z+18,side),'end connector')
    bolt = screw()
    np.testing.assert_allclose(bolt.bounds[1,2]-BOX_Z,6,atol=.001)
    for x,y in SEATS:
        b.clear(cage,c.advance(bolt,x,y),'installed M3')
        b.clear(cage,b.cylinder(7.8,-50,HEAD_SEAT-.01,x,y),'driver')
        b.clear(cage,b.cylinder(3.55,HEAD_SEAT,21,x,y),'shank')
        b.filled(cage,c.advance(c.annulus(18.9,4,HEAD_SEAT+.41,20),x,y),'load pad')
        b.blocked(cage,c.advance(bolt,x,y,.5),'head seated on pad')
    print('Passed eight M3 seats, open lid, end fittings and 80 mm radar path.')
    if vendor:
        check_vendor(cage, bolt, vendor)


def check_vendor(cage,bolt,folder):
    """Read only the manufacturer's reference solids needed for this comparison."""
    from OCP.STEPControl import STEPControl_Reader
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.StlAPI import StlAPI_Writer
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib

    def solids(name,indices):
        reader=STEPControl_Reader()
        reader.ReadFile(str(folder/(name+'.step')))
        if not reader.TransferRoots():
            raise ValueError('Could not import '+name)
        it=TopExp_Explorer(reader.OneShape(),TopAbs_SOLID)
        with tempfile.TemporaryDirectory() as tmp:
            for i in range(max(indices)+1):
                if not it.More():
                    raise ValueError('Unexpected RAK assembly revision')
                if i in indices:
                    solid=it.Current()
                    if name=='rak-enclosure' and i==0:
                        BRepMesh_IncrementalMesh(solid,.03,False,.16,True)
                        writer=StlAPI_Writer()
                        writer.ASCIIMode=False
                        path=Path(tmp)/'shell.stl'
                        writer.Write(solid,str(path))
                        yield tm.load_mesh(path)
                    else:
                        # The inserts' fine thread faces need no tessellation.
                        bounds=Bnd_Box()
                        BRepBndLib.AddOptimal_s(solid,bounds)
                        yield np.array([[p.X(),p.Y(),p.Z()] for p in
                                        (bounds.CornerMin(),bounds.CornerMax())])
                it.Next()

    shell,*inserts=solids('rak-enclosure',range(13))
    assert shell.is_volume
    np.testing.assert_allclose(shell.extents,[100,150,35],atol=.02)
    b.clear(cage,c.shift(shell,BOX_Z),'RAK floor')
    screws=tm.util.concatenate([c.advance(bolt,*xy) for xy in SEATS])
    b.clear(c.shift(shell,BOX_Z),screws,'through moulding')
    for xy in SEATS:
        bb=min(inserts,key=lambda p: np.linalg.norm(p.mean(0)[:2]-xy))
        np.testing.assert_allclose(bb.mean(0)[:2],xy,atol=.01)
        np.testing.assert_allclose(bb[0,2],2.6,atol=.01)
    panel,=solids('rak-solar-cover',[8])
    np.testing.assert_allclose(panel[:,:2],[[-45,-70],[45,70]],atol=.01)
    assert panel[0,2]+BOX_Z>49
    print('Passed RAK shell, eight external insert axes and solar bounds.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only',action='store_true')
    parser.add_argument('--vendor',type=Path,help='Directory of optional RAK STEP files, see rak-cage.md')
    args=parser.parse_args()
    if args.check_only:
        check(tm.load_mesh(STL),args.vendor)
        return
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/STL.name
        subprocess.run([os.getenv('OPENSCAD','openscad'),'--hardwarnings','-D',
                        'rak_part="cage"','-o',str(file),str(SRC)],check=True)
        cage=tm.load_mesh(file)
        check(cage,args.vendor)
        cage.export(STL)


def preview_parts():
    """Independent reference envelopes. The RAK case itself is bought hardware."""
    yield 'Body_Holder',tm.load_mesh(STL),'216865'
    pin=screw()
    yield 'Bolts_M3',tm.util.concatenate([c.advance(pin,x,y) for x,y in SEATS]),'cf8626'
    # Show the floor modification without prescribing a drilling diameter.
    holes = [b.cylinder(71,19,32),*[b.cylinder(3.6,19,27,x,y) for x,y in SEATS]]
    shell=tm.boolean.difference([rounded(100,150,12,20,54.5),*holes])
    yield 'Box_Unify',shell,'d6e0e0'
    yield 'Box_Seal',rounded(99,149,12,54.5,55.5),'294153'
    yield 'Box_Lid',rounded(100,150,12,55.5,65),'ece8dc'
    yield 'Box_Panel',rounded(90,140,5,65,65.1),'1a3246'
    for i in range(2):
        cells=[b.box([19.7,15.95,.04],[x*20.4,y*16.55,65.12])
               for x in np.arange(-1.5,2) for y in np.arange(-3.5,4)
               if int(x+y)%2==i]
        yield 'Box_Cells'+str(i),tm.util.concatenate(cells),('233f5c','264b6d')[i]
    # The wider part enters the floor. No compact-case locking nut.
    for name,piece,tint in c.hardware():
        if name in ('FaceSeal','Nut'):
            continue
        yield 'Radar_'+name,c.shift(piece,BOX_Z+21.65-PROJECTION),tint
    # Existing M8 and antenna use opposite short ends. X offsets are illustrative.
    def place(d,y0,y1,sign=1):
        return b.end_axis(b.cylinder(d,y0,y1),25,38,sign)
    for sign in (-1,1):
        yield ('LoRa' if sign>0 else 'M8')+'_Port',tm.boolean.union([
            place(14,75,78,sign),place(10,78,87,sign)]),'bb9756' if sign>0 else '778990'
    yield 'LoRa_Whip',tm.boolean.union([place(12,87,99),place(7,99,156)]),'263644'


if __name__=='__main__':
    main()
