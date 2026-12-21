"""Additional fitted P105 positions for the field and studio scenes."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'keyed'))
from check import b, c, p105, parts, rot, tm, panel_cable, panel_fit


def alternatives():
    # The main scene already carries both outward 25° mounts. Use each
    # mount’s own panel height and keep the floor gland in place.
    scene = tm.Scene()
    bolted = {name:tm.load_mesh(b.STL/'solar'/f'{name}.stl') for name in b.BEAMS.values()}
    panel = list(p105.display_parts())
    for direction, turn in [('left', -90), ('away', 0), ('right', 90)]:
        for angle in (15, 25, 45):
            if (turn,angle)==(0,25):
                continue

            def add(mount, name, mesh):
                key = f'{direction}{angle}_{mount}_Solar_{name}'
                model = rot(mesh,-90,0).apply_scale(.001)
                scene.add_geometry(model, geom_name=key, node_name=key)

            clipped = parts('B16',angle,turn)
            add('screwed','LeadAway',p105.cable(angle,turn,c.SOLAR))
            add('screwless','LeadAway',panel_cable(angle,turn,c.SOLAR))
            add('screwless','P105Adapter',clipped['Frame'])
            for i,end in enumerate(('RF','M8')):
                add('screwless','P105Rail'+end,clipped[f'Rail{i}'])
                add('screwless',f'Keeper{i}',clipped[f'Keeper{i}'])
                add('screwless',f'Support{1-i}',clipped[f'Riser{i}'])
                beam = c.shift(b.beam_mesh(bolted,70.5 if i else -70.5,angle),c.RISE)
                add('screwed',f'Support{i}',rot(beam,turn))
            add('screwed','Feet',rot(c.deck_locks(True),turn))
            add('screwed','BeamBolts',rot(p105.fit(p105.beam_bolts(),angle),turn))
            for label,mesh,_ in panel:
                if label=='Bolts':
                    for sign,end in [(-1,'M8'),(1,'RF')]:
                        screw=mesh.submesh([mesh.triangles_center[:,1]*sign>0],append=True)
                        add('screwed','P105Bolt'+end,p105.fit(screw,angle,turn))
                else:
                    add('screwed','P105'+label,p105.fit(mesh,angle,turn))
                    if label in ('Board','Skin','Cells','Junction'):
                        add('screwless','P105'+label,panel_fit(mesh,angle,turn))
    return scene.export(file_type='glb',include_normals=False)


if __name__=='__main__':
    Path(sys.argv[1]).write_bytes(alternatives())
