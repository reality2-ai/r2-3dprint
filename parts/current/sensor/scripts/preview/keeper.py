"""Installed split-pin envelope for the steel bracket, in case coordinates (mm)."""
import numpy as np
import trimesh as tm


def split_pin():
    # Sweep half-round wire around the eye. The two flat faces oppose one
    # another through the bore. Show the tails already spread below the bar.
    def curve(a, b, c, d):
        t = np.linspace(0, 1, 17)[:, None]
        return (1-t)**3*a + 3*t*(1-t)**2*b + 3*t*t*(1-t)*c + t**3*d

    half = np.vstack([
        [[-6.8, -2.5]],
        curve([-1.1, 1.4], [-.32, 1.94], [-.04, 2.5], [-.04, 3.6]),
        curve([-.04, 10.15], [-.04, 11.1], [-1.4, 11.4], [-1.4, 12.65]),
        curve([-1.4, 12.65], [-1.4, 13.42], [-.77, 14.05], [0, 14.05])[1:],
    ])
    mirror = half[-2::-1]*[-1, 1]
    mirror[-1] = [5.9, -1.88]
    path = np.vstack([half, mirror])
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    theta = np.linspace(-np.pi/2, np.pi/2, 21)
    r = 1.56  # 3.2 overall including the small gap between the flats
    rings = []
    for (x, z), (dx, dz) in zip(path, tangent):
        rings.extend((x-82-dz*r*np.cos(t), -74+r*np.sin(t), z+dx*r*np.cos(t)) for t in theta)
    faces = []
    n = len(theta)
    for i in range(len(path)-1):
        for j in range(n):
            a, b = i*n+j, i*n+(j+1)%n
            faces.extend([(a, b, b+n), (a, b+n, a+n)])
    end = len(rings)-n
    for j in range(1, n-1):
        faces.extend([(0, j+1, j), (end, end+j, end+j+1)])
    mesh = tm.Trimesh(rings, faces)
    if mesh.volume < 0:
        mesh.invert()
    assert mesh.is_volume
    return mesh.apply_translation([0,0,-1])
