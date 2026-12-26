"""Fit the P105 to the printed H2S uprights."""
from pathlib import Path
import sys

SENSOR = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(SENSOR/'tree-solar'))
from study import cradle, c, parts, rot, tm, model, base_items, panel_cable, place
from check import p105
from study import panel_transform, np
import flex


def fitted_scenes(base=SENSOR/"view/MarikoNode-73.glb"):
    # Reuse the housing hardware only. The old frame, keys, rails and
    # carrier are exclusive to the split-rail viewer.
    fixed = tm.load(SENSOR/'keyed/Keyed-B16.glb')
    fitted, alternatives = tm.Scene(), tm.Scene()
    # Take only the shared electronics, fittings and bracket. Rebuild the
    # housing and solar assembly whether the input was legacy or clipped.
    for name,mesh in tm.load(base).geometry.items():
        if not name.startswith(('Body_Shell','Lid_','Inlay_','Solar_','Front_Tree','Board_Screw')):
            fitted.add_geometry(mesh,geom_name=name,node_name=name)
    names={'FrontTree':'Front_Tree','Case':'Body_Shell','Lid':'Lid_Cover','AntennaBrace':'Solar_AntennaBrace'}
    names.update({f'BoardScrew{i}':f'Board_Screw{i}' for i in range(4)})
    names.update({f'Clip{i}{j}':f'Lid_Clip{i}{j}' for i in range(2) for j in range(4)})
    for key,name in names.items():
        mesh=fixed.geometry[key]
        if key=='Case':
            # The split-mount GLB remains historical. Fit the current socket
            # shell to the current solar assembly instead of reusing that case.
            current=rot(parts('B16')['Case'],-90,0).apply_scale(.001)
            current.visual=mesh.visual.copy()
            mesh=current
        fitted.add_geometry(mesh,geom_name=name,node_name=name)

    assembly = parts('B16')
    top = {k:m for k,m in base_items(assembly) if k in ('Frame','Pin0','Pin1')}
    panel = {k:flex.panel(cradle.lowered(m),k) for k,m,_ in p105.display_parts()
             if k in ('Board','Skin','Cells','Junction')}
    for angle,turn,pair in model(assembly):
        direction = {-90:'left',0:'away',90:'right'}[turn]
        tag = f'{direction}{angle}'
        def add(name,mesh):
            target = fitted if tag=='away25' else alternatives
            key = 'Solar_'+name if target is fitted else f'{tag}_Solar_{name}'
            part = rot(mesh,-90,0).apply_scale(.001)
            if target is fitted:
                source = {'LeadAway':'PVCable','P105Adapter':'Frame'}.get(name,name.replace('P105','PV'))
                material = fixed.geometry[source if source in fixed.geometry else 'Frame'].visual.material
                part.visual = tm.visual.TextureVisuals(material=material)
            target.add_geometry(part,geom_name=key,node_name=key)

        for i,m in enumerate(pair):
            add(f'Support{i}',m)
        for key,m in top.items():
            name = 'P105Adapter' if key=='Frame' else 'Cradle'+key
            add(name,place(m,angle,turn))
        for label,mesh in panel.items():
            placed = place(mesh,angle,turn)
            # GLB axes are (X,Z,-Y) in metres. Displacements have no translation.
            delta = mesh.vertex_attributes['_BOW'] @ panel_transform(angle,turn)[:3,:3].T
            placed.vertex_attributes['_BOW'] = (delta[:,[0,2,1]]*[.001,.001,-.001]).astype(np.float32)
            add('P105'+label,placed)
        add('LeadAway',panel_cable(angle,turn,c.SOLAR))

    return [s.export(file_type='glb',include_normals=False) for s in (fitted,alternatives)]
