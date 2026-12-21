"""Merge microscopic CGAL slivers before Bambu repositions the two rail copies."""
from pathlib import Path
import sys
import numpy as np
import trimesh as tm
import manifold3d as md

for name in sys.argv[1:]:
    path = Path(__file__).resolve().parent/'stl'/(name+'.stl')
    m = tm.load_mesh(path)
    if m.edges_unique_length.min() >= .0001:
        continue
    mesh = md.Mesh64(np.ascontiguousarray(m.vertices), np.ascontiguousarray(m.faces,dtype=np.uint64))
    reduced = md.Manifold(mesh).simplify(.0001).to_mesh64()
    result = tm.Trimesh(reduced.vert_properties[:,:3], reduced.tri_verts)
    assert result.is_volume and result.body_count==1 and abs(m.volume-result.volume)<.05
    print(name,len(m.faces),len(result.faces),result.edges_unique_length.min())
    result.export(path)
