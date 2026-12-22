"""Optional B14 service and antenna inserts. All printed parts come from the production STLs."""
import json
from pathlib import Path

import numpy as np
import trimesh as tm
import r16
import pod
from compact import SERVICE_FACE

from b14_inserts import OUT, placed, wifi_placed
from build import box, clear, cylinder, hex_prism


def export(scene, add):
    # Retain the fitted shell and lid transforms without the B16E2 or A3 wiring.
    kit = tm.Scene()
    for name, mesh in scene.geometry.items():
        if name.startswith(('Body_Shell', 'Lid_', 'Inlay_')):
            kit.add_geometry(mesh.copy(), node_name=name, geom_name=name)

    # Both builds share the outside USB-C fitting. The internal lead differs.
    for name, mesh, colour in pod.ports():
        add(name, mesh, colour, target=kit)

    wifi = tm.load_mesh(OUT / 'b14-wifi-blank.stl')
    add('RadioBlank_WiFi', wifi_placed(wifi), 'e7ebea', target=kit)

    for name, stem, x, color in [('Blank_RJ45', 'rj45-blank', -18.5, 'e7ebea'),
                                 ('Insert_Blank', 'usb-blank', 18.5, 'e7ebea'),
                                 ('Insert_Adapter', 'usb-m8', 18.5, 'e9a539')]:
        part = placed(tm.load_mesh(OUT / f'b14-{stem}.stl'), x)
        add(name, part, color, target=kit)
        if stem == 'usb-m8':
            adapter = part
        if stem != 'usb-blank':
            # A removable guide inside the 1.6 mm wide annular recess.
            diameter = 28.8 if x < 0 else 22.4
            guide = tm.boolean.difference([cylinder(diameter - 2.1, 1.2, 1.61),
                                           cylinder(diameter - 4.7, 1, 2)])
            add('Bead_' + stem.replace('-', '_'), placed(guide, x), 'd93340', target=kit)

    # Expose the far side of the service-end sample in the exploded view.
    sample = tm.load_mesh(OUT / 'port-test.stl').apply_translation([0, -SERVICE_FACE, 0])
    section = tm.boolean.intersection([sample, box([80, 32, 20], [0, -75, 9])])
    add('Body_Section', section, '397888', target=kit)

    # Illustrative five-pin fitting. Local Z=1 is the hex seat, 4.4 the nut face.
    # Pin positions are for visibility only. They do not specify a pinout.
    body = tm.boolean.difference([tm.boolean.union([cylinder(8, -8, 11),
                                                    hex_prism(11, -2, 1)]),
                                  cylinder(6.6, -9, -3)])
    nut = tm.boolean.difference([hex_prism(14, 4.4, 7.9), cylinder(8.1, 4, 8)])
    for name, mesh in [('Fitting_Barrel', body), ('Fitting_Nut', nut)]:
        fitting = placed(mesh, 18.5)
        clear(adapter, fitting, 'B14 adapter ' + name)
        clear(sample, fitting, 'B14 wall ' + name)
        add(name, fitting, 'c5cdd3', metal=.48, target=kit)
    add('Fitting_Core', placed(cylinder(6.55, -4, -3), 18.5), '252f38', target=kit)
    pins = [cylinder(.7, -7.6, -4, x, y) for x, y in
            [(0, 0), (-1.5, -1.5), (-1.5, 1.5), (1.5, -1.5), (1.5, 1.5)]]
    add('Fitting_Pins', placed(tm.util.concatenate(pins), 18.5), 'f2b647',
        metal=.38, target=kit)
    kit.export('b14.glb', include_normals=False)

    return kit


def add_variant(scene, kit, case, shell, add):
    """Append alternatives only to the embedded viewer after saving the Y31 GLB."""
    data=json.loads(Path(__file__).with_name('b14.json').read_text())
    posts=[r16.xy(*data['items'][f'H{i}'][:2]) for i in range(1,5)]
    np.testing.assert_allclose(sorted(posts),sorted(r16.POSTS))
    contour=r16.CS([[r16.xy(*p) for p in reversed(data['edge'])]])
    np.testing.assert_allclose(contour.area(),10762.3,atol=.01)
    pcb=r16.slab(contour-r16.pads(3.2),r16.SEAT,r16.TOP)

    for body in (shell, case):
        clear(body,r16.c.shift(pcb,.001),'B14 bare board')
    # Geometry already at the 73 mm case seat. Avoid the legacy board Z shift.
    variant=tm.Scene()
    add('Body_B14',shell,'397888',cut=True,target=variant)
    add('Board_B14',pcb,'26609c',cut=True,target=variant)
    for name,mesh,colour in r16.components(data,b14=True):
        add(name.replace('Board_', 'Board_B14_'),mesh,colour,cut=True,target=variant)
    for name,mesh in kit.geometry.items():
        if name.startswith(('Insert_', 'Fitting_')):
            variant.add_geometry(mesh.copy(),node_name=name,geom_name=name)
    for name,mesh in variant.geometry.items():
        scene.add_geometry(mesh,node_name=name,geom_name=name)
