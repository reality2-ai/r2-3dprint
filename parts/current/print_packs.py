"""Matched individual STL and 3MF archives for arbitrary slicers (lib3mf 2.5)."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import lib3mf
import numpy as np
import trimesh as tm


def portable_mesh(wrapper, filename, data):
    source = tm.load_mesh(BytesIO(data), file_type='stl')
    assert source.is_volume and abs(source.bounds[0,2]) < .001, filename
    model = wrapper.CreateModel()
    obj = model.AddMeshObject()
    obj.SetName(Path(filename).stem)
    obj.SetGeometry([lib3mf.Position(tuple(v)) for v in source.vertices],
                    [lib3mf.Triangle(tuple(f)) for f in source.faces])
    model.AddBuildItem(obj, wrapper.GetIdentityTransform())
    blob = bytes(model.QueryWriter('3mf').WriteToBuffer())
    # Check the file actually written, including unit, triangle order and coordinates.
    saved = wrapper.CreateModel()
    reader = saved.QueryReader('3mf')
    reader.SetStrictModeActive(True)
    reader.ReadFromBuffer(blob)
    assert not reader.GetWarningCount() and saved.GetUnit() == lib3mf.ModelUnit.MilliMeter
    objects = saved.GetMeshObjects()
    assert objects.MoveNext()
    mesh = objects.GetCurrentMeshObject()
    assert not objects.MoveNext() and mesh.IsManifoldAndOriented(), filename
    np.testing.assert_allclose([list(v.Coordinates) for v in mesh.GetVertices()], source.vertices,
                               atol=.0001,rtol=0,err_msg=filename)
    np.testing.assert_array_equal([list(t.Indices) for t in mesh.GetTriangleIndices()], source.faces)
    return blob


def write_packs(folder, name, files):
    wrapper = lib3mf.get_wrapper()
    folder.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=folder) as tmp:
        stls, models = [Path(tmp)/f'{name}-{suffix}.zip' for suffix in ('STLs','3MFs')]
        with ZipFile(stls,'w') as a, ZipFile(models,'w') as b:
            for path,data in sorted(files.items()):
                standard = path.endswith('.stl')
                model = portable_mesh(wrapper,path,data) if standard else data
                a.writestr(ZipInfo(stls.stem+'/'+path),data,compress_type=ZIP_DEFLATED)
                b.writestr(ZipInfo(models.stem+'/'+path.replace('.stl','.3mf')),model,
                           compress_type=ZIP_DEFLATED)
        for archive in (stls,models):
            archive.replace(folder/archive.name)
    print(f'Checked {len(files)-1} STL and 3MF pairs for {name}')
