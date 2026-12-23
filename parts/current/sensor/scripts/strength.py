"""Static elastic screening of the compact printed shell. Units mm, N, MPa.
Use a regular mesh of trilinear bricks with full integration. See strength.md.
"""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path

import numpy as np
import pyamg
import scipy.sparse as sp
from scipy.sparse.linalg import cg
from threadpoolctl import threadpool_limits
from vtkmodules.vtkIOGeometry import vtkSTLReader
from vtkmodules.vtkImagingStencil import vtkPolyDataToImageStencil, vtkImageStencilToImage
from vtkmodules.util.numpy_support import vtk_to_numpy

CORNERS = np.array(list(product([0,1], repeat=3)))


def mesh(file, step, part):
    """Select filled cells by their centre, with a node plane at the bolt seat."""
    reader = vtkSTLReader()
    reader.SetFileName(str(file))
    reader.Update()
    bound = np.array(reader.GetOutput().GetBounds()).reshape(3,2)
    ref = np.array([-64.,0.,52.6])
    if part=='eye':
        # Isolate the +Y keeper eye at its junction with the track.
        bound = np.array([[-95.,-69.],[53.,69.],[-1.,25.]])
        ref = np.array([-69.,54.,0.])
    elif part=='beam':
        ref = np.array([0.,-73.,0.])
    origin = ref + step*np.floor((bound[:,0]-ref)/step)
    size = np.ceil((bound[:,1]-origin)/step).astype(int)
    cut = vtkPolyDataToImageStencil()
    cut.SetInputConnection(reader.GetOutputPort())
    cut.SetOutputSpacing(step, step, step)
    cut.SetOutputOrigin(*(origin+step/2))
    cut.SetOutputWholeExtent(0,size[0]-1,0,size[1]-1,0,size[2]-1)
    img = vtkImageStencilToImage()
    img.SetInputConnection(cut.GetOutputPort())
    img.SetInsideValue(1)
    img.SetOutsideValue(0)
    img.Update()
    filled = vtk_to_numpy(img.GetOutput().GetPointData().GetScalars()).reshape(size,order='F')
    cells = np.argwhere(filled)
    if part=='eye':
        cells = cells[(origin[0]+step*(cells[:,0]+.5)) < -69]
    lattice = np.ravel_multi_index((cells[:,None,:]+CORNERS).transpose(2,0,1),size+1)
    nodes,idx = np.unique(lattice,return_inverse=True)
    points = np.array(np.unravel_index(nodes,size+1)).T*step + origin
    return points,idx.reshape(-1,8)


def element(step, young, nu=.35):
    """Isotropic material, engineering shear strains, 2 × 2 × 2 Gauss points."""
    mu = young/(2*(1+nu))
    C = np.diag([2*mu]*3+[mu]*3)
    C[:3,:3] += 2*mu*nu/(1-2*nu)
    signs = 2*CORNERS-1

    def strain(p):
        factors = 1+signs*p
        grad = signs*np.roll(factors,1,axis=1)*np.roll(factors,2,axis=1)/(4*step)
        B = np.zeros((6,24))
        B[[0,3,4],0::3] = grad.T
        B[[3,1,5],1::3] = grad.T
        B[[4,5,2],2::3] = grad.T
        return B

    ke = np.zeros((24,24))
    for xi in signs/np.sqrt(3):
        B = strain(xi)
        ke += B.T@C@B*(step/2)**3
    assert sum(np.linalg.eigvalsh(ke)<1e-7)==6
    return ke,C@strain(np.zeros(3))


def conditions(nodes,cells,h):
    x,y,z = nodes.T
    dy = np.abs(np.abs(y)-37.5)
    # Roller reactions at the two top flats and opposing bearing faces
    # of top and bottom heads. No rigid clamp on the outside wall.
    top = (np.abs(z-52.6)<.01)&(x>=-63.05)&(x<=-56.55)&(dy<=4.62)
    front = (np.abs(x+63.8)<=h*.51)&(dy>=6.5)&(dy<=9.2)&(np.abs(z-44.6)<=3.5)
    rear = (np.abs(x+55.5)<=h*.51)&(dy<=6)&(np.abs(z-14.6)<=5)
    for mask in [top,front,rear]:
        assert mask.sum()>=4, "insufficient support nodes"
    fixed = np.stack([front|rear,top,top],axis=1)
    gravity = np.zeros_like(nodes)
    # 4 N shell weight, 4 N radar, 6 N PCB/pack, 6 N lid and panel.
    gravity[:,2] = -4*np.bincount(cells.ravel(),minlength=len(nodes))/cells.size
    ring = (np.abs(np.hypot(x,y)-26)<1.8)&(np.abs(z-4)<=h*.52)
    assert ring.any()
    gravity[ring,2] -= 4/ring.sum()
    side = np.zeros_like(nodes)
    for sx,sy in product([-1,1],repeat=2):
        posts = (np.hypot(x-sx*37.5,y-sy*48.5)<3.6)&(np.abs(z-40.7)<=h*.52)
        corner = (np.hypot(x-sx*46.5,y-sy*70.5)<5)&(np.abs(z-69.8)<=h*.52)
        assert posts.any() and corner.any()
        gravity[posts,2] -= 1.5/posts.sum()
        gravity[corner,2] -= 1.5/corner.sum()
        # 20 N outwards at Z=150 via four corner feet and a vertical couple.
        side[corner,0] += 5/corner.sum()
        arm = np.abs(x[corner].mean())
        side[corner,2] -= sx*5*(150-z[corner].mean())/arm/corner.sum()
    np.testing.assert_allclose(gravity.sum(0),[0,0,-20],atol=1e-7)
    np.testing.assert_allclose(np.cross(nodes,side).sum(0),[0,3000,0],atol=1e-6)
    return fixed,{'gravity':gravity,'combined':gravity+side}


def uplift(nodes,h):
    """Separate uplift restraints. Stud roofs open, both lower ears engage."""
    x,y,z=nodes.T
    dy=np.abs(np.abs(y)-37.5)
    eye=(np.abs(x+82)<2.2)&(np.abs(z-2.5)<h*.58)&(np.abs(np.abs(y)-61.5)<=6)
    upper=(np.abs(x+55.5)<=h*.51)&(dy<=6)&(np.abs(z-44.6)<=5)
    lower=(np.abs(x+63.8)<=h*.51)&(dy>=6.5)&(dy<=9.2)&(np.abs(z-14.6)<=3.5)
    slot=(np.abs(x+66)<2.2)&(np.abs(dy-6.5)<h*.58)&(np.abs(z-44.6)<=4)
    assert all(a.sum()>=4 for a in [eye,upper,lower,slot])
    fixed=np.stack([upper|lower,slot,eye],axis=1)
    # Model pressure on each of the four socket roofs as distributed
    # resultants. Match all moments at the four actual key seats.
    pads=[]
    # Each key sits against its own closed stop. The opposite shoe
    # rotates 180 degrees, swapping the offsets of the two contact strips.
    for centre,sy in product([-36.95,39.05],[-1,1]):
        rx=centre*sy
        pad=(np.abs(x-rx)<3.7)&(np.abs(y-sy*84.5)<3.6)&(np.abs(z-(np.abs(y)-35.5))<h*.83)
        assert pad.sum()>=4
        pads.append(pad)
    centres=np.array([nodes[p].mean(0) for p in pads])
    loads={}
    for name,fx,fy in [('up',0,0),('toward',-40,0),('away',40,0),('across',0,40)]:
        load=np.zeros_like(nodes)
        # Share horizontal force across the receivers, with zero yaw.
        a=np.stack([np.ones(4),centres[:,0],centres[:,1]])
        weights=np.linalg.lstsq(a,[1,0,0],rcond=None)[0]
        horizontal=weights[:,None]*[fx,fy,0]
        residual=np.cross([0,0,190],[fx,fy,80])-np.cross(centres,horizontal).sum(0)
        reaction=np.linalg.lstsq(a,[80,-residual[1],residual[0]],rcond=None)[0]
        for p,force,up in zip(pads,horizontal,reaction):
            load[p]=(force+[0,0,up])/p.sum()
        np.testing.assert_allclose(load.sum(0),[fx,fy,80],atol=1e-6)
        np.testing.assert_allclose(np.cross(nodes,load).sum(0),[-190*fy,190*fx,0],atol=1e-6)
        loads[name]=load
    return fixed,loads


def bore_load(nodes,mask,axis,total):
    # Uniform traction over the nominal tap region. This measures the
    # surrounding plastic response, not thread shear or stripping strength.
    force=np.zeros_like(nodes)
    force[mask,axis]=total/mask.sum()
    return force


def local_conditions(nodes,h,part,angle):
    x,y,z = nodes.T
    force = np.zeros_like(nodes)
    if part=='eye':
        root = x==x.max()
        bore = (np.abs(x+82)<=2)&(np.abs(z-(3.5 if y.max()>65 else 3))<=h*.6)
        assert bore.any()
        force[bore,2] = -50/bore.sum()
    elif part=='shoe':
        # Print coordinates (X, height, 99 - |Y|). Restrain the original
        # case-side keys. Apply vertical load to the 88 mm return lip.
        keys=(abs(x+36.95)<3.8)|(abs(x-39.05)<3.8)
        root=(z>11)&(z<18.5)&(np.abs(y-(63.8-z))<=h*.85)&keys
        # Reference the rail top so the loading follows the shortened legs.
        rail_top=y.max()
        lip=(abs(x)<=44)&(abs(y-(rail_top-4))<h*.55)&(z>=14.3)&(z<=17.8)
        assert lip.sum()>30
        force[lip,1]=40/lip.sum()
        # Separate 40 N withdrawal and screw-axis sensitivity checks.
        # Exclude the recessed head and the pilot lead-in from thread loading.
        bore=(np.hypot(x,y-(rail_top-10))<1.33+h*.8)&(z>=2.5)&(z<=10.5)
        assert bore.sum()>8
        return np.repeat(root[:,None],3,axis=1),{
            'lip':force,'reverse':bore_load(nodes,bore,0,40),'axial':bore_load(nodes,bore,2,-40)}
    elif part=='carrier':
        # Hold the two bearing shelves without fixing any screw bores.
        root=(abs(x)<=44)&(abs(y)>=81.2)&(abs(y)<=84.7)&(abs(z-9.5)<h*.56)
        assert root.sum()>=20
        loads={}
        for name,u,v in [('forward',x,y),('side',y,x)]:
            load=np.zeros_like(nodes)
            # Frictionless 45 degree faces. Apply equal upward loads and
            # the opposing transverse forces that spread each channel.
            for rail,flank in product([-1,1],repeat=2):
                d=(v-rail*70.5)*flank
                face=(abs(u)<=50)&(d>=3.6)&(d<=6.4)&(abs(z+d-15.6)<h*.85)
                assert face.sum()>12
                load[face,2]=20/face.sum()
                load[face,1 if name=='forward' else 0]=flank*20/face.sum()
            np.testing.assert_allclose(load.sum(0),[0,0,80],atol=1e-7)
            loads[name]=load
        return np.repeat(root[:,None],3,axis=1),loads
    else:
        # Spacer printed sideways. Hold the two flanks of the male key
        # at the seated position. The plate plane stays at height 73.
        d=abs(z-6)
        root=(abs(x)<51)&(d>=3)&(d<=6)&(abs(y+76-d)<h*.85)
        assert root.sum()>=30
        for sign in [-1,1]:
            top = 73+33+90*np.sin(angle)+(8 if np.isclose(angle,np.pi/4) else 0)-x*np.tan(angle)
            contact = (np.abs(x-sign*24*np.cos(angle))<6)&(np.abs(-y-top)<h)
            assert contact.any()
            force[contact] = np.array([0,-20,0])/contact.sum()
        bore=(np.hypot(x-46.5,z-6)<1.33+h*.8)&(y>=-78.5)&(y<=-68.5)
        assert bore.sum()>8
        return np.repeat(root[:,None],3,axis=1),{
            'foot':force,'reverse':bore_load(nodes,bore,0,40),'axial':bore_load(nodes,bore,1,-40)}
    assert root.sum()>=6
    return np.repeat(root[:,None],3,axis=1),{part:force}


def solve(file,h,young,output,part,angle):
    nodes,cells = mesh(file,h,part)
    dofs = (cells[:,:,None]*3+np.arange(3)).reshape(-1,24)
    print(file.name,h,'mm',len(cells),'bricks',len(nodes),'nodes',flush=True)
    if part=='uplift':
        fixed,loads = uplift(nodes,h)
    elif part=='shell':
        fixed,loads = conditions(nodes,cells,h)
    else:
        fixed,loads = local_conditions(nodes,h,part,angle)
    ke,stress = element(h,young)
    # Assemble in node blocks to bound memory on the finer grid.
    pattern = sp.coo_matrix((np.ones(cells.size*8), (cells.repeat(8,axis=1).ravel(),
                             np.tile(cells,(1,8)).ravel())),shape=(len(nodes),)*2).tocsr()
    rows = np.repeat(np.arange(len(nodes)),np.diff(pattern.indptr))
    keys = rows*len(nodes)+pattern.indices
    data = np.zeros((len(keys),3,3))
    for i,j in product(range(8),repeat=2):
        loc = np.searchsorted(keys,cells[:,i]*len(nodes)+cells[:,j])
        data[loc] += ke[3*i:3*i+3,3*j:3*j+3]
    data *= (~fixed[rows])[:,:,None]*(~fixed[pattern.indices])[:,None,:]
    data[np.searchsorted(keys,np.arange(len(nodes))*(len(nodes)+1))] += fixed[:,:,None]*np.eye(3)*young*h
    K = sp.bsr_matrix((data,pattern.indices,pattern.indptr),shape=(nodes.size,)*2)
    B = np.tile(np.eye(3),(len(nodes),1))
    modes = np.column_stack([B,*[np.cross(nodes,axis).ravel() for axis in np.eye(3)]])
    modes[fixed.ravel()] = 0
    ml = pyamg.smoothed_aggregation_solver(K,B=modes,symmetry='symmetric',max_coarse=300)
    pre = ml.aspreconditioner(cycle='V')
    centres = nodes[cells].mean(axis=1)
    x,y,z = centres.T
    track = (x < -51)&(np.abs(np.abs(y)-37.5)<18)
    for name,load in loads.items():
        # The fraction of body weight on fixed nodes goes straight into the reaction.
        f = np.where(fixed,0,load).ravel()
        u,info = cg(K,f,M=pre,rtol=2e-7,maxiter=650)
        residual = np.linalg.norm(K@u-f)/np.linalg.norm(f)
        assert info==0 and residual<1e-6, (info,residual)
        sx,sy,sz,xy,xz,yz = (stress@u[dofs].T)
        vm = np.sqrt(.5*((sx-sy)**2+(sy-sz)**2+(sz-sx)**2)+3*(xy**2+xz**2+yz**2))
        disp = np.linalg.norm(u.reshape(-1,3),axis=1)
        area = vm[track] if part=='shell' else vm
        print(f'{name} max displacement {disp.max():.4f} mm at {nodes[disp.argmax()]}, '
              f'region p99 {np.percentile(area,99):.3f} MPa, peak {vm.max():.3f} MPa at '
              f'{centres[vm.argmax()]}, tensile Z max {sz.max():.3f} MPa, residual {residual:.2g}',flush=True)
        if output:
            np.savez(str(output)+'-'+name+'.npz',xyz=centres,vm=vm,displacement=disp[cells].mean(axis=1))


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--shell',type=Path,help='Override the shell STL for a baseline comparison')
    parser.add_argument('--part',choices=['shell','eye','beam','uplift','carrier','shoe'],default='shell')
    parser.add_argument('--angle',type=int,choices=[15,25,45],default=25)
    parser.add_argument('--step',type=float,choices=[2.,1.5,1.,.5],default=2.)
    parser.add_argument('--young',type=float,default=1500.)
    parser.add_argument('--output',type=Path)
    args = parser.parse_args()
    if args.part in ('shell','uplift') and args.step<1.5:
        parser.error('Use 1.5 or 2 mm for the full shell')
    ANGLE = np.deg2rad(args.angle)
    folder = Path(__file__).resolve().parents[1]/'stl'
    if args.part in ('shoe','carrier'):
        filename = folder/'solar'/f'{args.part}.stl'
    elif args.part=='beam':
        filename = folder/'solar'/('beam'+('' if args.angle==25 else '-'+str(args.angle))+'.stl')
    else:
        filename = args.shell or folder/'case/base.stl'
    with threadpool_limits(limits=1):
        solve(filename,args.step,args.young,args.output,args.part,ANGLE)
