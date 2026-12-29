"""B16E3-PH-R1 trial only. Run in the sibling PH-R1 review environment (README)."""
from math import hypot
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json

import numpy as np
import trimesh as tm
from shapely.geometry import Point

from build import ROOT, render
import tray_review as r1

X, Y = 53.50, 85.70
OD, BORE, HEIGHT = 5.0, 3.5, 8.5
PITCH, LEAD_MAX = 2.54, .66
BODY_X = 2.8
OD_MAX, HEIGHT_MAX, OFFSET = 5.05, 8.6, .25


def opening(mesh, z):
    # Measure both opposing faces independently to catch an off-centre cut.
    centre = np.array([X, Y, z])
    for axis, half in enumerate((3, 4)):
        for sign in (-1, 1):
            ray = sign * np.eye(3)[axis]
            hits, _, _ = mesh.ray.intersects_location([centre], [ray])
            assert len(hits) and abs(min((hits-centre) @ ray)-half) < .001, (z, ray, hits)
    # Sweep a square bounding the entire spacer down through the rounded slot.
    # Example stack, not part specifications: +0.10 OD, ±0.25 registration,
    # 0.10 inward print error on each side. Include the R1 corners in the test.
    half = (OD+.10)/2 + .25 + .10
    r1.clear(mesh, r1.box([X-half, Y-half, -1], [X+half, Y+half, 30]), 'slide')
    print(f'Z{z:g} window 6 x 8, trial stack leaves {3-half:.2f} X, {4-half:.2f} Y per side')


def check(folder):
    assert r1.PARTS.resolve() == ROOT.parent
    assert r1.sha(r1.PCB) == '7cd2907c988aa628fdd705be054b1dc78f7f2fa72c58a015f74ab28d53d2cfbc'
    assert (r1.PROBE_X, r1.CELL_Y, r1.AXIS, r1.CELL_R) == (X, Y, 14.75, 9.25)
    transform = [[0,-1,0,75.5], [-1,0,0,115.7], [0,0,1,r1.SUPPORT], [0,0,0,1]]
    parts = {}
    for name, z in [('tray', 4), ('cover', 22)]:
        mesh = tm.load_mesh(folder/(name+'.stl')).apply_transform(transform)
        assert mesh.is_volume and mesh.body_count == 1, name
        opening(mesh, z)
        parts[name] = mesh

    # This checks R1 placements, TH1 drills and pitch, cell seats, support
    # landings, case and lid. Its old Ø4 spacer results do not apply here.
    result = r1.check(parts)
    print(result['front'], 'front envelopes. F1 reserve still needs relief.')
    # Seated on the PCB, not on the tray. Check the whole thermistor body
    # above the standoff too; the sibling review's old probe ends at Z15.
    gauges = {}
    for label, diameter, height in [('nominal', OD, HEIGHT),
                                    ('drawing_max', OD_MAX, HEIGHT_MAX)]:
        for shift in (-OFFSET, 0, OFFSET):
            spacer = tm.creation.cylinder(radius=diameter/2, height=height, sections=128)
            spacer.apply_translation([X+shift, Y, height/2])
            body = r1.box([X+shift-BODY_X/2, Y-1.75, height],
                          [X+shift+BODY_X/2, Y+1.75, height+8])
            gauges[f'{label}_{shift}_spacer'] = spacer
            gauges[f'{label}_{shift}_body'] = body
    front, _ = r1.board_data()
    case, lid = [tm.load_mesh(path) for path in r1.INPUTS[-2:]]
    for label, gauge in gauges.items():
        for name, mesh in parts.items():  # cells and pads added by check()
            r1.clear(mesh, gauge, (name, label))
        for ref, (shape, height) in front.items():
            if ref != 'TH1':
                x, y, u, v = shape.bounds
                r1.clear(gauge, r1.box([x,y,0], [u,v,height]), (label, ref))
        world = gauge.copy().apply_transform([
            [1,0,0,-43.5],[0,-1,0,68.5],[0,0,1,42.3],[0,0,0,1]])
        r1.clear(world, case, (label, 'case'))
        world.apply_transform(np.diag([1,-1,-1,1])).apply_translation([0,0,73])
        r1.clear(world, lid, (label, 'lid'))

    dx = min(abs(x-X) for x in r1.CENTRES)
    rim = hypot(dx-OD/2, r1.AXIS-HEIGHT) - r1.CELL_R
    rim_max = hypot(dx-OFFSET-OD_MAX/2, r1.AXIS-HEIGHT_MAX) - r1.CELL_R
    gap = dx - r1.CELL_R - BODY_X/2
    assert rim > 0 and gap > .25
    print(f'Jacket gap at rim {rim:.3f}, at max body {gap:.2f} (±0.25 shift → {gap-.25:.2f} tight side)')

    # A shared circular bore, straight parallel leads on pitch. Flat annular
    # seating face assumed. Copper projection alone does not describe solder.
    doc = r1.parse(r1.PCB.read_text())
    th1 = next(f for f in r1.findall(doc, 'footprint') if r1.fp_ref(f) == 'TH1')
    for pad in r1.findall(th1, 'pad'):
        assert list(map(float, r1.find(pad, 'size')[1:])) == [1.7, 1.7]
    via = min(Point(X,Y).distance(Point(*map(float,r1.find(v,'at')[1:3])))
              - float(r1.find(v,'size')[1])/2 - OD/2 for v in r1.findall(doc,'via'))
    bore = (BORE-PITCH-LEAD_MAX)/2
    assert bore > 0 and via > 0
    print(f'Min lead margin {bore:.2f}, pad overlap {(PITCH+1.7-BORE)/2:.2f}, nearest via land {via:.2f}')
    print('HOLD for seating, unloaded leads and insulated thermal contact checks.')
    # Avoid presenting the sibling review's old Ø4 spacer/15 mm probe
    # figures as validation of this new 5 mm / 16.5 mm assembly.
    for key in ('minimum_jacket_gap_mm', 'probe_tip_above_axis_mm',
                'maximum_body_centre_below_axis_mm'):
        result.pop(key)
    report = dict(status='HOLD: CAD trial; physical seating and thermal contact untested',
        board_sha256=r1.sha(r1.PCB),
        inputs={str(p.relative_to(r1.PARTS)): r1.sha(p) for p in r1.INPUTS},
        generated_source_sha256=r1.sha(folder/'trial.scad'),
        slot_xy_mm=[6,8], centre_xy_mm=[X,Y],
        spacer_z_mm=[0,HEIGHT], body_z_mm=[HEIGHT,HEIGHT+8],
        max_spacer_od_height_mm=[OD_MAX,HEIGHT_MAX],
        checked_x_offsets_mm=[-OFFSET,0,OFFSET],
        jacket_rim_gap_nominal_mm=round(rim,4),
        jacket_rim_gap_max_part_offset_mm=round(rim_max,4),
        body_jacket_gap_at_offset_mm=round(gap-OFFSET,4),
        insertion_checked='Empty tray and cover; full vertical 5.8 mm square sweep',
        limitations=['No solder, actual end-slot lead path, tilt, contact pad or thermal test',
                    'Via/seating margin does not guarantee ±0.25 mm offset at PCB foot',
                    'F1 clearance reserve still requires a separate relief decision'],
        baseline_r1=result)
    return report, parts


def export(folder, output, report, parts):
    """Separate trial STLs, already oriented for printing, and a measured section."""
    output.mkdir(parents=True, exist_ok=True)
    meshes = {}
    for name in ('tray', 'cover'):
        mesh = tm.load_mesh(folder/(name+'.stl'))
        if name == 'cover':
            mesh.apply_transform(tm.transformations.rotation_matrix(np.pi, [1,0,0]))
        mesh.apply_translation(-mesh.bounds[0])
        assert mesh.is_volume and mesh.body_count == 1
        path = output/f'B16E3-TH1-trial-{name}.stl'
        mesh.export(path)
        meshes[path.name] = dict(sha256=r1.sha(path), size_mm=mesh.extents.round(4).tolist(),
                                orientation='roof down' if name == 'cover' else 'base down')
    report['trial_exports'] = meshes
    (output/'validation.json').write_text(json.dumps(report, indent=2)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Circle, Rectangle
    fig, ax = plt.subplots(figsize=(10,6))
    for name, colour in [('tray','#b66b15'), ('cover','#2b716c')]:
        section = tm.intersections.mesh_plane(parts[name], plane_origin=[0,Y,0],
                                              plane_normal=[0,1,0])
        ax.add_collection(LineCollection(section[:,:,[0,2]],
                                         colors=colour, linewidths=2, label=name))
    for cx in r1.CENTRES[1:]:
        ax.add_patch(Circle((cx,r1.AXIS), r1.CELL_R, fc='#e2e7ee', ec='#738093'))
    ax.add_patch(Rectangle((31,-1.6),45,1.6, fc='#386e46'))
    ax.add_patch(Rectangle((X-OD/2,0),OD,HEIGHT, fc='#b3b7bd', ec='#52575d'))
    ax.add_patch(Rectangle((X-BODY_X/2,HEIGHT),BODY_X,8, fc='#c96145', ec='#853824'))
    ax.annotate('Standoff rises from PCB\nØ5 × 8.5 mm', xy=(X,4), xytext=(34,0.3),
                arrowprops=dict(arrowstyle='->'), fontsize=10)
    ax.annotate('Thermistor envelope\nZ 8.5–16.5 mm', xy=(X,13), xytext=(34,17),
                arrowprops=dict(arrowstyle='->'), fontsize=10)
    ax.annotate('6 mm opening\n(8 mm along battery)', xy=(X,22), xytext=(59,25),
                arrowprops=dict(arrowstyle='->'), fontsize=10)
    ax.axhline(5.5, color='#b66b15', lw=.6, ls=':')
    ax.text(74.5,6,'Tray top 5.5',ha='right',fontsize=9)
    ax.set(xlim=(31,76),ylim=(-2,29),aspect='equal',xlabel='PCB X (mm)',
           ylabel='Height above PCB (mm)',title='TH1 rising through the holder · section at PCB Y85.7')
    ax.legend(loc='upper left')
    fig.text(.5,.025,'CAD fit trial: body seating assumed; solder, lead slots and thermal contact need a sample check.',
             ha='center', fontsize=9)
    fig.tight_layout(rect=[0,.06,1,1])
    fig.savefig(output/'board-up-section.png',dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export', type=Path, help='Write separate trial STLs, section and validation report')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    with TemporaryDirectory() as tmp:
        render(Path(tmp))
        report, parts = check(Path(tmp))
        if args.export:
            export(Path(tmp), args.export.resolve(), report, parts)
