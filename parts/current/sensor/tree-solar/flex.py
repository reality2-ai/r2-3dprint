"""Display the same prescribed bend as motion.py, without changing any print meshes."""
from cradle import tm, np, bow_section, BOW


def strips(mesh, planes):
    # Split long display triangles so the surface follows the curve between edges.
    if not len(planes):
        yield mesh
        return
    i = len(planes)//2
    for side,remaining in ((-1,planes[:i]),(1,planes[i+1:])):
        v,f,_ = tm.intersections.slice_faces_plane(mesh.vertices,mesh.faces,
                                                   np.array([0,side,0]),np.array([0,planes[i],0]))
        section = tm.Trimesh(v,f,process=False)
        if len(section.faces):
            yield from strips(section,remaining)


def panel(mesh, name, df=False):
    width,thick,seat = (75,2,9.1) if df else (74,3.6,7)
    radius,section = bow_section(width,thick,seat,BOW)
    if name in ('Junction','Box','Lead'):
        delta = np.zeros_like(mesh.vertices)
        delta[:,2] = BOW
    else:
        if not name.startswith('Eye'):
            mesh = tm.util.concatenate(list(strips(mesh,np.arange(-70,71,10))))
            mesh.merge_vertices()
        _,y,z = mesh.vertices.T
        bent_y,bent_z = section(y,z-seat)
        delta = np.column_stack((np.zeros_like(y),bent_y-y,bent_z-z))
    mesh.vertex_attributes['_BOW'] = np.asarray(delta,dtype=np.float32)
    return mesh
