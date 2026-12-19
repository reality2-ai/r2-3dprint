"""Subtract the outline after generating the rim to keep CGAL memory use low."""
from pathlib import Path
import sys
import trimesh as tm
tmp=Path(sys.argv[1])
lid=tm.boolean.difference([tm.load_mesh(tmp/name) for name in ('plain.stl','mark.stl')],engine='manifold')
assert lid.is_volume and lid.body_count==1
lid.export(sys.argv[2])
