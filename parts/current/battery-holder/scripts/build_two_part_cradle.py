#!/usr/bin/env python3
"""Export the two-part protected-18650 holder: clip base and taped contact frame.

Checks both meshes, that only the base touches the board, that nothing beyond
the foot is below 9.6 mm, frame/base clearance and snap engagement, bars,
dimples, tape slots, legs, preload, clips, thermistor post and retention.
Geometry only: tape, contact force, snap force and drop strength are unverified.
"""
import argparse
import json
import math
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import tempfile

from build import inspect, triangles, volume
from build_protected_cradle import axial_crossings

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/two_part_cradle.scad"
CELL_L, PRELOAD, TAPE, DIMPLE, END_T = 69, 0.4, 0.1, 1, 2
FOOT, DECK = 60, 3.2
UNDER, TOP, FIT, ROOF_CLEAR = 9.6, 20.7, 0.2, 0.4
SLOT_TOP = UNDER+0.3+0.3+6+0.3  # chamfer, gap, 6 mm tape, clearance
LEG_X, WINDOW = [24.2, 35.8], [26.8, 33.2, 4.9, 7.25]
MANIFOLD_WARNINGS = (
    "WARNING: Object may not be a valid 2-manifold and may need repair!",
    "EXPORT-WARNING: Exported object may not be a valid 2-manifold and may need repair")
TANGENT_PROBES = ("interference", "unexpected-interference", "relieved-interference")


def expect_hits(faces, y, z, expected):
    hits = axial_crossings(faces, y, z)
    assert len(hits) == len(expected) and all(abs(a-b)<0.005 for a,b in zip(hits, expected)), (hits, expected)
    return hits


def views(faces):
    swapped = [tuple((p[1],p[0],p[2]) for p in face) for face in faces]
    vertical = [tuple((p[2],p[0],p[1]) for p in face) for face in faces]
    return swapped, vertical


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cells", type=int, choices=(2, 3), default=2)
    parser.add_argument("--shells", action="store_true", help="build the original separate-shell geometry")
    parser.add_argument("--fit-d", type=float, help="slim holder design diameter in mm (default from SCAD)")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "stl")
    args = parser.parse_args()
    if args.fit_d is not None and (args.shells or not math.isfinite(args.fit_d) or args.fit_d <= 0):
        parser.error("--fit-d requires a positive finite diameter and a slim holder")
    CELLS, SLIM = args.cells, not args.shells
    env = os.environ.copy()
    env.setdefault("QT_QPA_PLATFORM", "offscreen")
    scad = os.environ.get("OPENSCAD", "openscad")
    defines = ["-D", f"cells={CELLS}", "-D", f"slim={str(SLIM).lower()}"]
    if args.fit_d is not None:
        defines += ["-D", f"fit_d={args.fit_d}"]
    # Query the model so edits in the Customizer source and CLI overrides feed
    # the same dimensional checks. ECHO output is rounded to six significant digits.
    with tempfile.TemporaryDirectory() as directory:
        params = Path(directory) / "parameters.echo"
        subprocess.run([scad, "-o", str(params), "-D", 'part="build-parameters"',
                        *defines, str(SOURCE)], check=True, env=env)
        echo = params.read_text().strip()
        if not echo.startswith("ECHO: ["):
            raise RuntimeError(echo)
        FIT_D, thermistor_gap = json.loads(echo.removeprefix("ECHO: "))
    name = f"battery-{CELLS}-protected-two-part"
    if not SLIM:
        name += "-shells"
    elif FIT_D != 18.5:
        name += f"-{FIT_D}mm"
    BASE_STL = args.output_dir / f"{name}-base.stl"
    FRAME_STL = args.output_dir / f"{name}-frame.stl"
    R, LANE = FIT_D/2, FIT_D/2+0.05  # cell and lane radii
    PITCH, OUT_R = (FIT_D+1.5, LANE+1.45) if SLIM else (22.1, 10.65)
    AXIS = DECK+R  # cells rest on the deck
    CY = [OUT_R+i*PITCH for i in range(CELLS)]
    WIDTH = 2*OUT_R+(CELLS-1)*PITCH
    LIP_TOP = 1.4+1.8+R+OUT_R*math.sin(math.radians(25))
    RAIL_Z = LIP_TOP+FIT  # over the clip lips
    BEAD_Z = AXIS-math.sqrt(max(0, (LANE+2)**2-(PITCH/2)**2))  # 0.05 mm from both cells
    RAILS = [[0, CY[0]-R-0.3]]+([] if SLIM else [[CY[i]+R+0.3, CY[i+1]-R-0.3] for i in range(CELLS-1)])+[[CY[-1]+R+0.3, WIDTH]]
    gap = CELL_L-PRELOAD
    neg_plane, pos_plane = FOOT/2-gap/2, FOOT/2+gap/2
    neg_face, pos_face = neg_plane-TAPE-DIMPLE, pos_plane+TAPE
    neg_out, pos_out = neg_face-END_T, pos_face+END_T
    jobs = [(p, p, ()) for p in (
        "base", "frame", "frame-print", "base-frame", "snap-retention", "interference",
        "unexpected-interference", "relieved-interference", "footprint", "below-ends",
        "thermistor-clearance", "bead-cells")]
    if SLIM:
        jobs.append(("reversed-before-contact", "reversed-before-contact", ()))
    jobs += [(f"retention-{i}", "retention", ("-D", f"probe_cell={i}")) for i in range(CELLS)]
    jobs += [(f"frame-retention-{i}", "frame-retention", ("-D", f"probe_cell={i}")) for i in range(CELLS)]
    with tempfile.TemporaryDirectory(prefix="two-part-cradle-") as temp:
        def export(job):
            name, part, extra = job
            path = Path(temp) / f"{name}.stl"
            result = subprocess.run(
                [scad, "-o", str(path),
                 "-D", f'part="{part}"', *defines, *extra, str(SOURCE)],
                capture_output=True, text=True, env=env)
            log = result.stdout+result.stderr
            empty = "Current top level object is empty" in log
            if part in TANGENT_PROBES:
                for warning in MANIFOLD_WARNINGS:
                    log = log.replace(warning, "")
            if "ERROR:" in log or "WARNING:" in log or (result.returncode and not empty):
                raise RuntimeError(f"{name}:\n{log}")
            return name, path

        with ThreadPoolExecutor(max_workers=4) as pool:
            paths = dict(pool.map(export, jobs))

        # ---- Base: 60 mm clip foot, post and lugs.
        base = triangles(paths["base"])
        report = {"cells": CELLS, "slim": SLIM, "fit_d_mm": FIT_D,
                  "base": inspect(paths["base"], [FOOT, WIDTH, LIP_TOP if SLIM else 16.6002])}
        b_swapped, b_vertical = views(base)
        if SLIM:
            for cy in CY:
                # The stroke along Y is common to both signs. Only + has the X stroke.
                for x in (27, 33):
                    expect_hits(b_vertical, x, cy+1, [0, DECK-0.4])
                expect_hits(b_vertical, 28, cy, [0, DECK])
                expect_hits(b_vertical, 34, cy, [0, DECK-0.4])
            for x in (25, 35):
                # Both reversal stops run flush to the outside of the wall.
                for inset in (0.6, 0.025):
                    expect_hits(b_vertical, x, WIDTH-inset, [0, LIP_TOP-0.4])
        inspect(paths["footprint"], [FOOT, WIDTH, 0.01])  # only the base touches the board
        report["footprint_mm"] = [FOOT, WIDTH]
        openings = []
        for cy in ([] if SLIM else CY):
            for x in (24, 36):
                profile = [p for face in base for p in face
                           if abs(p[0]-x)<0.001 and p[2]>AXIS and abs(p[1]-cy)<11]
                opening = (min(p[1] for p in profile if p[1]>cy)
                           -max(p[1] for p in profile if p[1]<cy))
                assert abs(opening-16.5925)<0.005, (cy, x, opening)
                openings.append(round(opening, 4))
        report["lip_opening_mm"] = sorted(set(openings))
        for x in (12, 48):
            if SLIM:  # one block: outer walls and dividers 1.45 mm at the equator
                expect_hits(b_swapped, x, AXIS, [0, *[y for cy in CY for y in (cy-LANE, cy+LANE)], WIDTH])
                # Still on the cell arcs 1 mm above the axis, below every lip.
                arc = math.sqrt(LANE**2-1)
                expect_hits(b_swapped, x, AXIS+1.0, [0, *[y for cy in CY for y in (cy-arc, cy+arc)], WIDTH])
                # Outer lips at 25 degrees (inner face 8.2 mm from the axis), divider lips at 15.
                lip, div = (LANE*math.cos(math.radians(a)) for a in (25, 15))
                inner = [y for cy in CY for y in (cy-div, cy+div)][1:-1]
                expect_hits(b_swapped, x, AXIS+4.0, [0, CY[0]-lip, *inner, CY[-1]+lip, WIDTH])
                report["lip_opening_mm"] = {"lanes": FIT_D+0.1,
                                            "outer_cells_lip_to_divider": round(lip+div, 4),
                                            "middle_cell_between_dividers": round(2*div, 4),
                                            "outer_lip_over_drawn_cell": round(R-lip, 4),
                                            "divider_lip_over_drawn_cell": round(R-div, 4),
                                            "divider_lip_over_18mm_cell": round(9-div, 4),
                                            "divider_top_width": round(PITCH-2*div, 4)}
            else:
                expect_hits(b_swapped, x, AXIS, [y for cy in CY for y in (cy-OUT_R, cy-9.05, cy+9.05, cy+OUT_R)])
        # Thermistor post with its 90-degree cone; lugs with outward hooks.
        mid = (CY[thermistor_gap]+CY[thermistor_gap+1])/2
        apex = BEAD_Z-2*math.sqrt(2)
        expect_hits(b_vertical, 30, mid+0.5, [0, apex+0.5])  # 90-degree cone
        expect_hits(b_vertical, 27.7, mid, [0, BEAD_Z-0.8])
        post, face = [mid-1, mid+1], RAILS[0][1]+0.1
        if SLIM:
            # Probe the side recess and the sloping back of its buttress.
            for z,outer,inner in [(4.75,3.05,4.85),(5.2,2.2,4.85-1.35*.45/1.65)]:
                expect_hits(b_swapped,28,z,[outer,inner,*post,WIDTH-inner,WIDTH-outer])
            expect_hits(b_vertical,30,2.55,[0,DECK,5.05,5.85])
            report["solid_catch_mm"] = {"width": 6.4, "leg_thickness": 1.5,
                                         "recess": .85, "engagement": .6, "vertical_play": .15}
        else:
            expect_hits(b_swapped, 28, 4.5, [face, face+1.85, *post, WIDTH-face-1.85, WIDTH-face])
            expect_hits(b_swapped, 28, 5.2, [face-0.9, face+1.85, *post, WIDTH-face-1.85, WIDTH-face+0.9])
            cam = 5.6+0.65/0.95*(6.65-5.6)  # at face minus 0.25 mm
            expect_hits(b_vertical,30,face-.25,[0,DECK,5.05,cam])
            report["snap_hook_mm"] = {"x":[27,33],"catch_z":5.05,"depth_beyond_leg":.8}
        floor = DECK-1.5 if SLIM else DECK  # groove beside the hook
        if SLIM:  # open groove from the post's slot to the -Y edge, nothing above it anywhere
            exit_x, jog = 25.5, mid-1-1.5
            for y in (0.3, face+0.7, 5, CY[0], jog+0.75):
                expect_hits(b_vertical, exit_x, y, [0, floor])
            for x in (exit_x, 28, 30):
                expect_hits(b_vertical, x, jog+0.75, [0, floor])
            expect_hits(b_vertical, 30, mid-0.5, [0, floor])  # slot down the post
            expect_hits(b_swapped, exit_x, 2.5, [jog+1.5, WIDTH])  # straight out to the edge
            expect_hits(b_swapped, 30, 2.5, [0, jog, mid, WIDTH])  # under the post's slot
            expect_hits(b_swapped, 30, 1.0, [0, WIDTH])  # 1.7 mm floor under it
            # Above the deck, both lugs and the post's +Y half remain.
            back = 6.3-1.45*.9/1.65
            expect_hits(b_swapped,30,4.0,[3.05,back,mid,mid+1,WIDTH-back,WIDTH-3.05])
            report["thermistor_wire_groove_mm"] = {"width": 1.5, "floor_z": round(floor, 3),
                                                   "path_xy": [[30, round(mid, 3)], [30, round(jog+0.75, 3)],
                                                               [exit_x, round(jog+0.75, 3)], [exit_x, 0]],
                                                   "open_from_above": True}
        report["thermistor_bead_centre_z"] = round(BEAD_Z, 3)

        # ---- Frame: printed upside down, flat top on the bed.
        frame_width = WIDTH + (1.4 if SLIM else 0)
        report["frame_print"] = inspect(paths["frame-print"], [pos_out-neg_out, frame_width, TOP-DECK-0.1])
        frame = triangles(paths["frame"])
        f_swapped, f_vertical = views(frame)
        xs = [p[0] for face in frame for p in face]
        zs = [p[2] for face in frame for p in face]
        assert abs(min(xs)-neg_out)<0.001 and abs(max(xs)-pos_out)<0.001
        assert abs(min(zs)-DECK-0.1)<0.001 and abs(max(zs)-TOP)<0.001
        report["assembled_mm"] = {"x": [neg_out, pos_out], "width": frame_width, "top": TOP,
                                  "below_18mm_cell_tops": round(DECK+18-TOP, 4)}
        # Bars, full width; dimples on the negative bar only.
        for cy in CY:
            expect_hits(f_vertical, neg_out+0.5, cy+3, [UNDER, TOP])
            expect_hits(f_vertical, pos_out-0.5, cy+3, [UNDER, TOP])
            expect_hits(frame, cy, AXIS, [neg_out, neg_face+DIMPLE, pos_face, pos_out])
            expect_hits(frame, cy+3, AXIS, [neg_out, neg_face, pos_face, pos_out])
        for x in (neg_out+0.5, pos_out-0.5):
            expect_hits(f_swapped, x, AXIS, [0, WIDTH])
        # Rails: deep beyond the foot, over the lips along the clips, legs between.
        for a, b in RAILS:
            y = (a+b)/2
            for x in (-0.5, FOOT+0.5):  # off-centre: clear of the recessed marks
                expect_hits(f_vertical, x, a+0.3, [UNDER, TOP])
            for x in (12, 48):
                expect_hits(f_vertical, x, y, [RAIL_Z, TOP])
        for a, b in (RAILS[0], RAILS[-1]):
            y = (a+b)/2
            keyed = SLIM and a > WIDTH/2
            if SLIM:
                y = WIDTH-.95 if keyed else .95
            ends = [25.6, 34.4] if keyed else LEG_X
            for x in (25, 35):
                expect_hits(f_vertical, x, y, [RAIL_Z if keyed else DECK+0.1, TOP])
            solid = [DECK+.1,TOP]
            expect_hits(f_vertical,30,y,solid if SLIM else [DECK+.1,WINDOW[2],WINDOW[3],TOP])
            if SLIM:
                for height in (4.5,5.4,6.3,10,15):
                    hits = [x for x in axial_crossings(frame,y,height) if 0 < x < FOOT]
                    assert len(hits)==2 and all(abs(x-a)<.005 for x,a in zip(hits,ends)), hits
                # Check the two bridge anchors and the central gap for the lug.
                anchor_y = WIDTH-2.6 if keyed else 2.6
                expect_hits(frame,anchor_y,5.25,[ends[0],26.55,33.45,ends[1]])
            expect_hits(frame, y, 4, ends)
        if SLIM:
            for z,lo,hi in [(4.55,.65,2.8),(5.2,.65,2.05),(12,-.3,1.2),(8.2,-.7,2.05-1.65*.85/2.2)]:
                expect_hits(f_swapped,30,z,[lo,hi,WIDTH-hi,WIDTH-lo])
        expect_hits(f_vertical, 30, mid, [RAIL_Z if SLIM else BEAD_Z+2+FIT, TOP])
        # Roof over the cell shoulders, 0.4 mm outside each cell, full length.
        r = R+ROOF_CLEAR
        for z in (RAIL_Z+0.05, 18.5, TOP-0.65):
            w = math.sqrt(r*r-(z-AXIS)**2)
            for x in (neg_out+0.5, -3, 12, 30, 48, FOOT+3, pos_out-0.5):
                hits = [0, WIDTH] if x in (neg_out+0.5, pos_out-0.5) else \
                    [0, *[y for cy in CY for y in (cy-w, cy+w)], WIDTH]
                if SLIM and x == 30:
                    hits[0],hits[-1] = -.3,WIDTH+.3
                expect_hits(f_swapped, x, z, hits)
        w_top = math.sqrt(r*r-(TOP-0.6-AXIS)**2)
        expect_hits(f_swapped, 12, TOP-0.3, [0, *[y for cy in CY for y in (cy-w_top, cy+w_top)], WIDTH])
        report["roof_mm"] = {"from_z": round(RAIL_Z, 4), "clearance_to_cells": ROOF_CLEAR,
                             "gap_over_each_cell_at_top": round(2*w_top, 3),
                             "centre_width_at_rail_z": round(CY[1]-CY[0]-2*math.sqrt(r*r-(RAIL_Z-AXIS)**2), 3)}
        # Probe both edges of every 2.1 mm slot in both assembled and print poses.
        printed = triangles(paths["frame-print"])
        _, p_vertical = views(printed)
        for face, direction in ((neg_face, 1), (pos_face, -1)):
            for a, b in RAILS:
                y = (a+b)/2
                for distance in (0.05, 0.75, 1.45, 2.05, 2.15):
                    x = face + direction*distance
                    bottom = SLOT_TOP if distance < 2.1 else UNDER
                    expect_hits(f_vertical, x, y, [bottom, TOP])
                    expect_hits(p_vertical, x, WIDTH-y, [0, TOP-bottom])
        expect_hits(f_swapped, neg_face+0.75, 15.5, [])  # clear across both rails
        # Verify handedness independently of the now symmetric contact exits.
        if SLIM:
            for x in (25, 35):
                expect_hits(p_vertical, x, WIDTH-.95, [0, TOP-DECK-0.1])
                expect_hits(p_vertical, x, .95, [0, TOP-RAIL_Z])
        assert abs(volume(printed)-volume(frame)) < 1e-5*volume(frame)  # STL rounding only
        report["tape_slots_mm"] = {"exits_per_bar": 2, "width_from_bar": 2.1, "open_below_to_z": round(SLOT_TOP, 4),
                                   "bar_join_height": round(TOP-SLOT_TOP, 4),
                                   "tape_band_z": [UNDER+0.6, UNDER+6.6]}
        report["taped_contact_gap_mm"] = round(pos_plane-neg_plane, 4)
        report["nominal_taped_preload_mm"] = round(CELL_L-(pos_plane-neg_plane), 4)

        for name, _, _ in jobs:
            if name in ("base", "frame", "frame-print", "footprint"):
                continue
            path = paths[name]
            faces = triangles(path) if path.exists() else []
            measured = volume(faces)
            if name.startswith("frame-retention"):
                assert measured > 1, (name, measured)  # the roof holds every cell down
            elif name.startswith("retention"):
                assert measured > 1, (name, measured)  # slim: the divider lips hold the middle cell too
            elif name == "snap-retention":
                # The SCAD probe clips to the two disjoint retaining faces.
                for side, (lo, hi) in zip(("right", "left"), [(0,WIDTH/2),(WIDTH/2,WIDTH)]):
                    hook = [f for f in faces if all(lo-0.001 <= p[1] <= hi+0.001 for p in f)]
                    caught = volume(hook)
                    assert caught > 0.5, (side, caught)
                    report[f"snap_{side}_mm3"] = round(caught, 6)
            elif name == "reversed-before-contact":
                for lo, hi in ((24, 25.4), (34.6, 36)):
                    stop = [f for f in faces if all(lo-0.001 <= p[0] <= hi+0.001 for p in f)]
                    assert volume(stop) > 0.5, (name, lo, volume(stop))
            elif name == "interference":
                assert 0 < measured < CELLS*0.2*math.pi*9**2, measured
            else:
                assert measured < 0.001, (name, measured)
            report[name+"_mm3"] = round(measured, 6)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(paths["base"], BASE_STL)
        shutil.copyfile(paths["frame-print"], FRAME_STL)
        print(BASE_STL.name, FRAME_STL.name, report, flush=True)


if __name__ == "__main__":
    main()
