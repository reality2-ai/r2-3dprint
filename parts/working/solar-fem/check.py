"""Numerical checks independent of part selection and loads."""
import numpy as np
from study_fem import brick, E, NU, CORNERS, stiffness, solve

h=1.25
K, stress=brick(h)
assert np.allclose(K,K.T)
assert (np.linalg.eigvalsh(K) < 1e-9).sum()==6
dims=(3,4,5)
x=np.indices(dims).reshape(3,-1).T*h
el=np.ravel_multi_index((np.indices((2,3,4)).reshape(3,-1).T[:,None]+CORNERS).T,dims).T.astype('i')
A=stiffness(x,el,K)
# Uniform uniaxial tension with free Poisson contraction. Interior forces cancel.
u=x*[1,-NU,-NU]/E
assert np.allclose(u[el].reshape(-1,24)@stress.T,[1,0,0,0,0,0],atol=1e-10)
res=(A@u.ravel()).reshape(-1,3)
assert np.max(abs(res[x[:,0]==h]))<1e-10
assert np.isclose(res[x[:,0]==0,0].sum(),-3*4*h*h)
assert np.allclose(res[:,1:],0)
# A 20:1 cantilever loaded in bending. Uniform force on free face, 4 cells across.
L=80
x=np.indices((L+1,5,5)).reshape(3,-1).T.astype(float)
el=np.ravel_multi_index((np.indices((L,4,4)).reshape(3,-1).T[:,None]+CORNERS).T,(L+1,5,5)).T.astype('i')
f=np.zeros_like(x)
f[x[:,0]==L,2]=1/25
_,u,vm,it,err=next(solve(x,el,1,x[:,0]==0,[('tip',f)]))
tip=u[x[:,0]==L,2].mean()
exact=L**3/(3*E*(4**4/12))
print('Axial patch passed. Beam tip',tip,'mm vs Euler-Bernoulli',exact,'mm. Force error',err,'N')
assert abs(tip/exact-1)<.08
