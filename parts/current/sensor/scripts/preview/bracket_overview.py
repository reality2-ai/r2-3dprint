"""Orthographic assembly views from the inspection CAD, in millimetres."""
from base64 import b64encode
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter
import trimesh as tm

from keeper import split_pin

ROOT = Path(__file__).resolve().parents[2]
COLOURS = {'plate': (181,199,211), 'strip': (75,174,166), 'bolt': (229,164,77),
           'nut': (78,102,128), 'pin': (195,87,54), 'shell': (119,179,226)}


def render(items, yaw, elevation, size):
    # GLB uses Y up. Keep the plate upright and the heads towards the reader.
    a,e = np.deg2rad([yaw,elevation])
    right = np.array([np.sin(a),0,-np.cos(a)])
    eye = np.array([np.cos(a)*np.cos(e), np.sin(e), np.sin(a)*np.cos(e)])
    basis = np.array([right, np.cross(right,eye), eye]).T
    points = [m.vertices@basis for m,k in items]
    lo,hi = np.vstack(points).min(0), np.vstack(points).max(0)
    scale = min((np.array(size)-10)/(hi-lo)[:2])
    offset = np.array([*size,0])/2-(hi+lo)/2*scale
    out = np.full((size[1],size[0],3),255,dtype=np.uint8)
    for ghost in (False,True):
        z = np.full(out.shape[:2],-1e4,dtype=np.float32)
        rgb = np.zeros_like(out)
        for (mesh,kind),xyz in zip(items,points):
            if (kind=='shell') != ghost:
                continue
            verts=xyz*scale+offset
            normals=mesh.face_normals@basis
            colours = np.array(COLOURS[kind])
            for face, n in zip(mesh.faces,normals):
                if n[2] < 1e-6:
                    continue
                tri=verts[face]
                x0,y0=np.ceil(tri.min(0)[:2]).astype(int)
                x1,y1=np.floor(tri.max(0)[:2]).astype(int)+1
                if x1<=x0 or y1<=y0:
                    continue
                p,q,r=tri
                u,v=q-p,r-p
                det=u[0]*v[1]-u[1]*v[0]
                if abs(det)<1e-7:
                    continue
                y,x=np.ogrid[y0:y1,x0:x1]
                x,y=x-p[0],y-p[1]
                s,t=(v[1]*x-v[0]*y)/det,(u[0]*y-u[1]*x)/det
                d=p[2]+s*u[2]+t*v[2]
                local=z[y0:y1,x0:x1]
                mask=(s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)&(d>local)
                local[mask]=d[mask]
                diffuse=.66+.39*max(0,n@[-.45,-.62,.64])+.13*n[2]
                spec=42*max(0,n@[-.25,-.33,.91])**18
                rgb[y0:y1,x0:x1][mask]=np.clip(colours*diffuse+spec,0,255)
        valid=z>-9999
        if not valid.any():
            continue
        edge=maximum_filter(z,3)-minimum_filter(z,3)>scale*.8
        shade=gaussian_filter((maximum_filter(z,9)>z+6).astype('f'),3)
        opacity=np.where(edge,.58,.22) if ghost else 1
        shaded=rgb*(1-.19*shade-.27*edge)[:,:,None]
        alpha=(valid*opacity)[:,:,None]
        out=(out*(1-alpha)+shaded*alpha).astype('uint8')
    buffer=BytesIO()
    Image.fromarray(out).save(buffer,format='PNG')
    return b64encode(buffer.getvalue()).decode()


def generate():
    plate = tm.load(ROOT/'view/MarikoNode-73-bracket.glb').geometry
    case = tm.load(ROOT/'view/MarikoNode-73.glb').geometry
    body = case['Body_Shell'].copy().apply_scale(1000)
    # Crop the actual case to show the tracks and keeper eyes only.
    section=tm.boolean.intersection([body,tm.creation.box([65,100,200]).apply_translation([-75,35,0])])
    bar=case['Pin_Retainer'].copy().apply_scale(1000)
    split=split_pin().apply_transform(tm.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
    assembly=[(bar,'pin'), (split,'pin'), (section,'shell')]
    for name,mesh in plate.items():
        kind=next(k for k in ('plate','strip','nut','bolt') if k in name.lower() or k=='bolt')
        assembly.append((mesh.apply_scale(1000),kind))
    # Spread one pair along its axes without stretching the bolt shanks.
    bolts=[m for m in plate['Bracket_M10x40'].split() if m.centroid[2]>0]
    assert len(bolts)==2
    detail=[(m.apply_translation([47,0,0]),'bolt') for m in bolts]
    detail.append((plate['Bracket_Strip0'].copy().apply_translation([3,0,0]),'strip'))
    for key in ('Bracket_Nut00','Bracket_Nut01'):
        detail.append((plate[key].copy().apply_translation([-21,0,0]),'nut'))
    svg=Path(__file__).with_name('overview.svg.in').read_text()
    svg=svg.replace('__ASSEMBLY__',render(assembly,54,20,(2040,1200)))
    svg=svg.replace('__DETAIL__',render(detail,55,17,(990,780)))
    (ROOT/'fabrication/overview.svg').write_text(svg)


if __name__=='__main__':
    generate()
