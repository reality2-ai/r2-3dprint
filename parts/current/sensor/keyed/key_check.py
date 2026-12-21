"""Relative in-plane stiffness of flat ASA keys, not a strength rating.

Plane stress, mm and N. Like the earlier shell study we use a common
elastic modulus of 1500 MPa and Poisson ratio 0.35. Two walls are modelled
as 0.8 mm along the contour. In the core, count only the 3+5 skins and
neglect sparse infill. Use a second mesh and an all-solid comparison.
"""
from pathlib import Path
import os, subprocess, tempfile

import manifold3d as md
from matplotlib.path import Path as Outline
import numpy as np
from scipy.spatial import Delaunay, cKDTree
from skfem import Basis, ElementTriP1, ElementVector, MeshTri, asm, condense, solve
from skfem.models.elasticity import linear_elasticity, plane_stress
import trimesh as tm

HERE=Path(__file__).resolve().parent

def section(path):
    m=tm.load_mesh(path)
    solid=md.Manifold(md.Mesh(m.vertices.astype('float32'),m.faces.astype('uint32')))
    assert m.is_volume and abs(m.extents[2]-4)<.001
    return solid.slice(2).simplify(.001)

def mesh(profile,step):
    loop,=profile.to_polygons()
    inside=Outline(loop).contains_points
    edges=np.vstack([np.linspace(a,b,int(np.ceil(np.linalg.norm(b-a)/step)),endpoint=False)
                     for a,b in zip(loop,np.roll(loop,-1,axis=0))])
    x,y=np.mgrid[-7.5:7.5:step,-11.6:10.75:step]
    grid=np.c_[x.ravel(),y.ravel()]
    pts=np.vstack([edges,grid[inside(grid)&(cKDTree(edges).query(grid)[0]>.7*step)]])
    cells=Delaunay(pts).simplices
    tri=pts[cells]
    areas=np.abs(np.linalg.det(tri[:,1:]-tri[:,:1]))
    cells=cells[inside(tri.mean(axis=1)) & (areas>step**2*.00001)]
    m=MeshTri(pts.T.copy(),cells.T.copy())
    assert abs(np.abs(m.mapping().detA).sum()/2-profile.area()) < .002
    return m

def screen(profile,h):
    m=mesh(profile,h)
    basis=Basis(m,ElementVector(ElementTriP1()))
    # Weights by effective through-thickness. Omit sparse core material.
    core=np.zeros(m.nelements,dtype=bool)
    for polygon in profile.offset(-.8).to_polygons():
        core ^= Outline(polygon).contains_points(m.p[:,m.t].mean(axis=1).T)
    law=linear_elasticity(*plane_stress(1500.,.35))
    full=asm(law,basis)*4
    normal=full-asm(law,basis.with_elements(np.flatnonzero(core)))*2.4
    x,y=m.p
    z=88-y
    head=basis.nodal_dofs[:,z>=96-.0001].ravel()
    tips=np.where(np.abs(x)>4.679, z<80,False)
    dof=basis.nodal_dofs[0,tips]
    disp=basis.zeros()
    disp[dof]=-.52*np.sign(x[tips])
    fixed=np.r_[head,dof]
    for stiffness in [normal,full]:
        u=solve(*condense(stiffness,basis.zeros(),x=disp.copy(),D=fixed))
        # N per prong to close by 0.52 mm, averaged across both sides.
        squeeze=(u@(stiffness@u))/(2*.52)
        # One arm carries the entire 40 N comparison load. Horizontal
        # restraint only along the upper lip and lower shelf bearing bands.
        # Suppress a rigid vertical shift at the centre of the head.
        right=np.isclose(x,4.)
        bearing=right&(((z>80.2)&(z<82))|((z>91.85)&(z<95.95)))
        restraint=np.r_[basis.nodal_dofs[0,bearing],basis.nodal_dofs[1,np.argmax(z)]]
        contact=basis.nodal_dofs[0,np.isclose(x,-4.)&(z>82.05)&(z<91.4)]
        f=basis.zeros()
        f[contact]=40/len(contact)
        slip=solve(*condense(stiffness,f,D=restraint))
        yield squeeze, slip[contact].mean()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        ref=Path(tmp)/'reference.stl'
        subprocess.run([os.getenv('OPENSCAD','openscad'),'-D','model="reference"','--hardwarnings',
                        '--export-format','binstl','-o',ref,HERE/'mount.scad'],check=True)
        for pitch in [.18,.12,.08]:
            for file in [ref,HERE/'stl/key.stl']:
                profile=section(file)
                simple,solid=screen(profile,pitch)
                print(f'{pitch:.2f} {file.stem}  standard {simple[0]:.2f} N {simple[1]:.5f} mm'
                      f'  solid {solid[0]:.2f} N {solid[1]:.5f} mm',flush=True)
