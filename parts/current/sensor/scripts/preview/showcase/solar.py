"""Fit the P105 to the printed H2S uprights and to the bolted mount."""
from pathlib import Path
import sys

SENSOR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(SENSOR/'tree-solar'))
from study import b, c, parts, rot, tm, model, base_items, panel_cable, place
from check import p105


def fitted_scenes():
    # Reuse the housing hardware only. The old frame, keys, rails and
    # carrier are exclusive to the split-rail viewer.
    fixed = tm.load(SENSOR/'keyed/Keyed-B16.glb')
    fitted, alternatives = tm.Scene(), tm.Scene()
    for name, mesh in fixed.geometry.items():
        if name in ('FrontTree','Case','Lid','AntennaBrace') or name.startswith(('BoardScrew','Clip')):
            fitted.add_geometry(mesh,geom_name=name,node_name=name)

    assembly = parts('B16')
    top = {k:m for k,m in base_items(assembly) if k in ('Frame','Pin0','Pin1','Stop')}
    panel = list(p105.display_parts())
    bolted = {name:tm.load_mesh(b.STL/'solar'/f'{name}.stl') for name in b.BEAMS.values()}
    for angle,turn,rear,pair in model(assembly):
        direction = {-90:'left',0:'away' if rear else 'tall',90:'right'}[turn]
        tag = f'{direction}{angle}'
        def add(mount,name,mesh):
            target = fitted if tag=='away25' else alternatives
            key = name if target is fitted else f'{tag}_{mount}_Solar_{name}'
            part = rot(mesh,-90,0).apply_scale(.001)
            if target is fitted:
                source = {'LeadAway':'PVCable','P105Adapter':'Frame'}.get(name,name.replace('P105','PV'))
                material = fixed.geometry[source if source in fixed.geometry else 'Frame'].visual.material
                part.visual = tm.visual.TextureVisuals(material=material)
            target.add_geometry(part,geom_name=key,node_name=key)

        for i,m in enumerate(pair):
            add('screwless',f'Support{i}',m)
        for key,m in top.items():
            name = 'P105Adapter' if key=='Frame' else 'Cradle'+key
            add('screwless',name,place(m,angle,turn,rear))
        for label,mesh,_ in panel:
            if label in ('Board','Skin','Cells','Junction'):
                add('screwless','P105'+label,place(mesh,angle,turn,rear))
        add('screwless','LeadAway',panel_cable(angle,turn,c.SOLAR,rear))

        # The original full B16 supplies the bolted default. Tall is a
        # clipped-only option sharing the outward bolted geometry.
        if tag=='away25' or direction=='tall':
            continue
        add('screwed','LeadAway',p105.cable(angle,turn,c.SOLAR))
        for i in (0,1):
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
    return [s.export(file_type='glb',include_normals=False) for s in (fitted,alternatives)]
