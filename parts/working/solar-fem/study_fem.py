"""Screen the current H2S mount. N, mm, MPa. Linear elastic, small displacements."""
import base64
from io import BytesIO
import itertools
import json
from pathlib import Path
import sys

import numpy as np
import pyamg
from scipy import ndimage, sparse
from scipy.sparse.linalg import cg
import trimesh as tm

SOURCE = Path(__file__).resolve().parents[2] / 'current/sensor/tree-solar/Tree-solar.html'
E, NU = 1500., .35   # assumed solid, isotropic reference material
CORNERS = np.array(list(itertools.product([0, 1], repeat=3)))


def brick(h):
    """Trilinear 8-node hex, full 2x2x2 integration, stress at element centre."""
    mu = E/(2*(1+NU))
    lam = 2*mu*NU/(1-2*NU)
    D = np.diag([2*mu]*3+[mu]*3)
    D[:3, :3] += lam
    signs = 2*CORNERS-1

    def strain(q):
        v = 1+signs*q
        x,y,z = (signs*v[:, [1,2,0]]*v[:, [2,0,1]]/(4*h)).T
        B = np.zeros((6,24))
        B[0,0::3], B[1,1::3], B[2,2::3] = x,y,z
        B[3,0::3], B[3,1::3] = y,x
        B[4,1::3], B[4,2::3] = z,y
        B[5,0::3], B[5,2::3] = z,x
        return B

    K = sum(B.T@D@B for B in map(strain, signs/np.sqrt(3))) * (h/2)**3
    return K, D@strain(0)


def grid(mesh,h):
    """Even/odd test at cell centres, by scanline along X at each Z slice."""
    start = np.floor(mesh.bounds[0]/h)*h + h*np.array([.0017,.0023,.0031])
    shape = np.ceil((mesh.bounds[1]-start)/h).astype(int)
    fill = np.zeros(shape,dtype=bool)
    for k in range(shape[2]):
        lines = tm.intersections.mesh_plane(mesh,[0,0,1],start+[0,0,(k+.5)*h])
        a,b = ((lines-start)/h-.5).transpose(1,0,2)
        for j in range(shape[1]):
            hit = (a[:,1]>j) != (b[:,1]>j)
            p,q = a[hit], b[hit]
            x = p[:,0]+(q[:,0]-p[:,0])*(j-p[:,1])/(q[:,1]-p[:,1])
            fill[:,j,k] = np.searchsorted(np.sort(x),np.arange(shape[0])) % 2
    labels,n = ndimage.label(fill)
    if n > 1:
        # Reject a pitch that loses a significant feature (e.g. a lip).
        sizes = np.bincount(labels.ravel())[1:]
        assert sizes.max()/sizes.sum() > .995, (h, sizes)
        fill = labels == (sizes.argmax()+1)
    ratio = fill.sum()*h**3/mesh.volume
    assert .90 < ratio < 1.1, ratio
    idx = np.argwhere(fill)
    grid_shape = shape+1
    unique, elems = np.unique(np.ravel_multi_index((idx[:,None]+CORNERS).T,grid_shape).T,
                              return_inverse=True)
    nodes = np.array(np.unravel_index(unique,grid_shape)).T*h+start
    return nodes, elems.reshape(-1,8).astype(np.int32), ratio


def stiffness(x, el, K):
    # Assemble 3x3 nodal blocks, summing at shared nodes.
    n = len(x)
    rows,cols = np.broadcast_arrays(el[:,:,None],el[:,None,:])
    pattern = sparse.csr_matrix((np.ones(rows.size,np.int8),
                                 (rows.ravel(),cols.ravel())),shape=(n,n))
    data = np.zeros((pattern.nnz,3,3))
    for j in range(8):
        # Entries of each CSR row are sorted by column index.
        row = el[:,j]
        inds = pattern.indptr[row]
        end = pattern.indptr[row+1]
        for i in range(8):
            lo,hi = inds,end
            for _ in range(5):  # at most 27 adjacent nodes
                mid = (lo+hi)//2
                mask = pattern.indices[mid] < el[:,i]
                hi,lo = np.where(mask,hi,mid),np.where(mask,mid+1,lo)
            assert (pattern.indices[lo]==el[:,i]).all()
            data[lo] += K[3*j:3*j+3,3*i:3*i+3]
    return sparse.bsr_matrix((data,pattern.indices,pattern.indptr),shape=(3*n,3*n))


def solve(x,el,h,fixed,cases):
    K, stress = brick(h)
    A = stiffness(x,el,K)
    free = np.repeat(~fixed,3)
    Af = A.tocsr()[free][:,free].tobsr(blocksize=(3,3))
    X = x[~fixed]
    rigid = np.hstack([np.tile(np.eye(3),(len(X),1)),
                       np.cross((X-X.mean(0))[:,None],np.eye(3)).reshape(-1,3)])
    ml = pyamg.smoothed_aggregation_solver(Af,B=rigid, symmetry='symmetric',
                smooth=('energy',{'degree':2}),max_coarse=350)
    pre = ml.aspreconditioner()
    for label,f in cases:
        assert not np.any(f[fixed])
        u = np.zeros(f.size)
        its = []
        u[free],status = cg(Af,f.ravel()[free],M=pre,rtol=1e-7,maxiter=700,
                            callback=lambda _: its.append(1))
        assert status == 0, status
        residual = (A@u).reshape(-1,3)-f
        balance = np.linalg.norm(residual[fixed].sum(0)+f.sum(0))
        assert balance < .001
        u = u.reshape(-1,3)
        s = u[el].reshape(-1,24)@stress.T
        vm = np.sqrt(.5*((s[:,:3]-np.roll(s[:,:3],1,axis=1))**2).sum(1)
                     +3*(s[:,3:]**2).sum(1))
        yield label, u, vm, len(its), balance


def forces(points,patches,load,e,normal):
    """Distribute load to patches, preserving the X centroid and total force."""
    weights = np.array([w for _,w in patches],float)
    x = np.array([points[m,0].mean() for m,_ in patches])
    assert np.isfinite(x).all()
    weights /= weights.sum()
    delta = x-weights@x
    weights *= 1 + delta*(e-weights@x)/(weights@delta**2)
    assert np.allclose([weights.sum(),weights@x],[1,e])
    f = np.zeros_like(points)
    for (m,_),w in zip(patches,weights):
        f[m] += normal*load*w/m.sum()
    return f


def setup(name,x,h,poses):
    X,Y,Z = x.T
    cases = []
    if name=='Pin0':
        # Approximate bearing with narrow restrained bands in all three
        # fork fingers. Apply signed lug reactions to opposite pin faces.
        fixed = (abs(X)<1.1) | (abs(abs(X)-31)<1.1)
        for label,e,F in [('P105',18,33.004),('DF',47,42)]:
            f = np.zeros_like(x)
            for sign in [-1,1]:
                force = .5*F*(.5+sign*e/33)
                patch = (abs(X-sign*16.5)<7.5) & (np.sign(force)*(Z+8.5)<-3.6+h*.7)
                assert patch.any()
                f[patch,2] = force/patch.sum()
            cases.append((label,f))
    elif name.endswith('Frame'):
        df = name.startswith('DF')
        fixed = ((abs(abs(X)-16.5)<7.9) & (abs(abs(Y)-70.5)<4.15+h)
                 & (abs(Z+8.5)<3.85+h))
        # Upward pull on the undersides of the retaining lips.
        spans = [(-93,-72),(-24.75,24.75),(73,96),(147,187)] if df else [
                 (-93.5,-72),(-24.75,24.75),(102,129.5)]
        e,F = (47,42) if df else (18,33.004)
        band = (abs(Y)>=(69.8 if df else 68.7)-.5*h)&(abs(Y)<=(75 if df else 73)+.5*h)
        # Select lowest lip node in each column above the panel.
        upper = np.where(band & (Z>10),Z,np.inf)
        _,col = np.unique(np.round(x[:,:2]/h),axis=0,return_inverse=True)
        low = np.full(col.max()+1,np.inf)
        np.minimum.at(low,col,upper)
        lip = band & (Z==low[col])
        # Tributary lengths along the panel, bounded halfway between saddles.
        mid = np.mean(spans,axis=1)
        lengths = np.diff([spans[0][0],*((mid[1:]+mid[:-1])/2),spans[-1][1]])
        for split in [.5,1.]:
            f = np.zeros_like(x)
            for sign,fraction in [(1,split),(-1,1-split)]:
                patches = [(lip & (Y*sign>0) & (X>lo)&(X<hi),w)
                           for (lo,hi),w in zip(spans,lengths)]
                f += forces(x,patches,F*fraction,e,np.array([0,0,1]))
            cases.append(('even' if split==.5 else 'one-edge',f))
    else:
        # Restrain only the two pads inside the case sockets.
        fixed = (abs(Y)<84.6)&(abs(abs(X)-38)<5.3)&(abs(Z-42.5)<12)
        pose = np.array(poses[name.split('H')[0]]).reshape(4,4).T
        local = tm.transform_points(x,np.linalg.inv(pose))
        U,V,W = local.T
        normal = pose[:3,2]
        bearing = (abs(abs(V)-70.5)<4.15+h)&(abs(W+8.5)<3.85+h)
        for label,e,F in [('P105',18,33.004),('DF',47,42)]:
            # Each lug bridges adjacent fingers. Split its force between them.
            patches = [(bearing & (abs(U-c)<width),w) for c,width,w in
                       [(-31,5.9,.25-e/66),(0,7.9,.5),(31,5.9,.25+e/66)]]
            # Preserve applied moment with signed bearing reactions.
            loc = np.array([U[m].mean() for m,_ in patches])
            assert np.isfinite(loc).all()
            w = np.array([a for _,a in patches])
            w += np.array([-1,0,1])*(e-w@loc)/(loc[2]-loc[0])
            f = np.zeros_like(x)
            for (m,_),a in zip(patches,w):
                f[m] += normal*F*.5*a/m.sum()
            cases.append((label,f))
    assert fixed.any()
    for label,f in cases:
        panel_force = 42 if label=='DF' or name=='DFFrame' else 33.004
        assert np.isclose(np.linalg.norm(f.sum(0)),panel_force if name.endswith('Frame') else panel_force/2)
    return fixed,cases


def run(name,h,glb,poses,folder):
    x,el,ratio = grid(glb.geometry[name],h)
    fixed,cases = setup(name,x,h,poses)
    print('grid',name,h,len(el),ratio,flush=True)
    centres = x[el].mean(axis=1)
    for label,u,vm,it,err in solve(x,el,h,fixed,cases):
        d = np.linalg.norm(u,axis=1)
        row = dict(part=name,h=h,load=label,elements=len(el),volume_ratio=float(ratio),
                   max_mm=d.max(),p99_MPa=np.percentile(vm,99),max_MPa=vm.max(),
                   peak_xyz=centres[vm.argmax()].round(1).tolist(),iterations=it,balance_N=err)
        print(json.dumps(row),flush=True)
        np.savez_compressed(folder/f'{name}-{h}-{label}.npz',row=json.dumps(row),
                            xyz=centres.astype('f'),vm=vm.astype('f'),d=d[el].mean(1).astype('f'))


if __name__=='__main__':
    page = SOURCE.read_bytes()
    poses = json.loads(page.split(b'const treePoses=')[1].split(b',treeData=')[0])
    glb = tm.load(BytesIO(base64.b64decode(page.split(b"treeData='")[1].split(b"'")[0])),file_type='glb')
    for name in sys.argv[2:]:
        run(name,float(sys.argv[1]),glb,poses,Path.cwd())
