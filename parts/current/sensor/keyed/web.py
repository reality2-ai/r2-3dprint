"""Export both keyed assemblies and their cutaways for the two web viewers."""
import base64, json
from pathlib import Path
import sys

from check import HERE, parts, rot, tm
from antenna_clip import fitted, section
from service_check import parked_lead
# Use the same fitted electronics, cables and panel as the integral prototype.
sys.path.insert(0, str(HERE.parent/'integral'))
from preview import model


def with_brace(*args):
    return dict(parts(*args,legacy=True), AntennaBrace=fitted())


def cutaway(board):
    scene=tm.Scene()
    for name,mesh,colour in section(board,parts(board,legacy=True)['Shoe0']):
        assert mesh.is_volume
        mesh=rot(mesh,-90,0).apply_scale(.001)
        mesh.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(
            baseColorFactor=list(bytes.fromhex(colour))+[255],roughnessFactor=.65,metallicFactor=0))
        scene.add_geometry(mesh,node_name=name,geom_name=name)
    return base64.b64encode(scene.export(file_type='glb',include_normals=False)).decode()


def export(path):
    payload = {}
    for board in ('B14', 'B16'):
        payload[board], details = model(board, with_brace, HERE/f'Keyed-{board}.glb', service_lead=parked_lead)
        payload.update(details)
        payload['antenna'+board]=cutaway(board)
    path.write_text(json.dumps(payload, separators=(',', ':')))


if __name__ == '__main__':
    export(Path(sys.argv[1]))
