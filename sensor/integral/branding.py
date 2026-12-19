"""Cut the blind press-fit recess and generate the optional dual-colour lid."""
from pathlib import Path
import sys
import numpy as np
import trimesh as tm


def split(blank, cutter, depth):
    tree = tm.boolean.intersection([blank, cutter], engine='manifold')
    body = tm.boolean.difference([blank, cutter], engine='manifold')
    for part in (tree,body):
        assert part.is_volume and part.body_count == 1
    np.testing.assert_allclose(body.bounds, blank.bounds, atol=.001)
    assert abs(blank.volume-body.volume-tree.volume)<.01
    # Every exposed vertex lies on the original drafted wall or on the
    # back of the inlay. The lid prints with its outer surface at Z=0.
    x,_,z=tree.vertices.T
    angle=np.radians(.75)
    inset=z if depth==.2 else (54-x)*np.cos(angle)+(z-69.8)*np.sin(angle)
    assert np.minimum(abs(inset),abs(inset-depth)).max()<.001
    if depth==.2:
        np.testing.assert_allclose(tree.extents,[88.32,80,.2],atol=.002)
    else:
        np.testing.assert_allclose(tree.copy().apply_transform(tm.transformations.rotation_matrix(-angle,[0,1,0])).extents[1:],[41.4,45.664],atol=.002)
        assert z.min()>4.5 and z.max()<50.4
    return body,tree


def build(folder,stem):
    def read(k):
        return tm.load_mesh(folder/(k+'.stl'))
    blank=read('plain' if stem=='lid' else stem+'-blank')
    target=Path(__file__).parent/'stl'
    if stem=='lid':
        body,tree=split(blank,read('lid-fill'),.2)
    else:
        body,_=split(blank,read('front-mark'),.8)
        relief=read('leaf-relief')
        assert relief.is_volume and relief.body_count==2
        cut=tm.boolean.difference([body,relief],engine='manifold')
        assert cut.is_volume and cut.body_count==1 and .2<body.volume-cut.volume<.6
        cut.export(target/(stem+'.stl'))
        return
    body.export(target/(stem+'-body.stl'))
    tree.export(target/(stem+'-tree.stl'))


if __name__=='__main__':
    build(Path(sys.argv[1]),sys.argv[2])
