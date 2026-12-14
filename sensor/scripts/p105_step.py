"""Convert Voltaic's P105 R7 STEP file to a display mesh. Requires gmsh and networkx."""
import hashlib
from pathlib import Path
import sys

import gmsh
import numpy as np
import trimesh as tm

import p105

source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != '831f743c6b58e2dfcb87ec837bc5c392923fef8a57a83069d96f4c5d32b19fe9':
    raise ValueError('Recheck STEP revision and solid order before updating the reference.')
gmsh.initialize()
gmsh.option.setNumber('General.Terminal',0)
model = gmsh.model
model.occ.importShapes(str(source))
model.occ.synchronize()
for key,value in [('MeshSizeMax',12),('MeshSizeMin',.2),('MeshSizeFromCurvature',28),
                  ('MeshSizeExtendFromBoundary',0)]:
    gmsh.option.setNumber('Mesh.'+key,value)
model.mesh.generate(2)
tags,xyz,_ = model.mesh.getNodes()
points = np.array(xyz).reshape(-1,3)[np.argsort(tags)]
tags = np.sort(tags)
solids = []
# 1 board, 10 cell faces, 1 laminate and 1 junction box. The remaining solids are the
# folded shipping lead and plug. The assembly shows an installed cable path.
for i in range(1,14):
    if i==12:  # Replace the overlapping R7 laminate with the datasheet envelope.
        continue
    faces = []
    for _,surface in model.getBoundary([(3,i)],oriented=True):
        _,nodes = model.mesh.getElementsByType(2,abs(surface))
        indices = np.searchsorted(tags,nodes).reshape(-1,3)
        faces.append(indices[:,::-1] if surface<0 else indices)
    mesh = tm.Trimesh(vertices=points.copy(),faces=np.vstack(faces))
    mesh.remove_unreferenced_vertices()
    mesh.fix_normals(multibody=True)
    assert mesh.is_volume
    mesh.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[0,0,1]))
    if i==1:
        offset = [*(p105.CENTRE-mesh.bounds.mean(0)[:2]),22-mesh.bounds[0,2]]
    solids.append(mesh.apply_translation(offset))
gmsh.finalize()
p105.export_reference(solids[0],tm.util.concatenate(solids[1:11]),solids[11])
