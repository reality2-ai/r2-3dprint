#!/usr/bin/env python3
"""Export the two-cell protected-18650 clip whose taped end bars hang from side arms.

The 60 x 43.4 mm foot is the open-ended clip's. Checks the mesh, that only the
foot touches the board, that nothing outside it drops below a 45-degree line
from the cell bottoms, end-bar and dimple geometry, preload, clips, groove and
retention. Geometry only: tape, contact force and bar flex are unverified.
"""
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
SOURCE = ROOT / "src/end_arm_cradle.scad"
TARGET = ROOT / "stl/battery-2-protected-end-arm-tray.stl"
CELL_L, PRELOAD, TAPE, DIMPLE, END_T = 69, 0.4, 0.1, 1, 1
FOOT, WIDTH = 60, 43.4
CY = [10.65, 32.75]
AXIS, DECK, BAR_TOP, ARM_TOP, MARK_TOP = 12.2, 3.2, 18.2, 17.7, 18.1
LIFT = 0.05  # arm undersides sit this far above the 45-degree limit
ARMS = [[0.02, 1.35], [19.95, 23.45], [42.05, 43.38]]
CLIPS = [[0, 24], [36, 60]]
MANIFOLD_WARNINGS = (
    "WARNING: Object may not be a valid 2-manifold and may need repair!",
    "EXPORT-WARNING: Exported object may not be a valid 2-manifold and may need repair")
TANGENT_PROBES = ("interference", "unexpected-interference", "relieved-interference")


def expect_hits(faces, y, z, expected):
    hits = axial_crossings(faces, y, z)
    assert len(hits) == len(expected) and all(abs(a-b)<0.005 for a,b in zip(hits, expected)), (hits, expected)
    return hits


def main():
    env = os.environ.copy()
    env.setdefault("QT_QPA_PLATFORM", "offscreen")
    gap = CELL_L-PRELOAD
    neg_plane, pos_plane = FOOT/2-gap/2, FOOT/2+gap/2
    neg_face, pos_face = neg_plane-TAPE-DIMPLE, pos_plane+TAPE
    neg_out, pos_out = neg_face-END_T, pos_face+END_T
    jobs = [(p, p, ()) for p in (
        "tray", "interference", "unexpected-interference", "relieved-interference",
        "footprint", "unsupported", "thermistor-clearance")]
    jobs += [(f"retention-{i}", "retention", ("-D", f"probe_cell={i}")) for i in range(2)]
    with tempfile.TemporaryDirectory(prefix="end-arm-cradle-") as temp:
        def export(job):
            name, part, extra = job
            path = Path(temp) / f"{name}.stl"
            result = subprocess.run(
                [os.environ.get("OPENSCAD", "openscad"), "-o", str(path),
                 "-D", f'part="{part}"', *extra, str(SOURCE)],
                capture_output=True, text=True, env=env)
            log = result.stdout+result.stderr
            empty = "Current top level object is empty" in log
            # Cells tangent to the floor can leave zero-volume faces.
            if part in TANGENT_PROBES:
                for warning in MANIFOLD_WARNINGS:
                    log = log.replace(warning, "")
            if "ERROR:" in log or "WARNING:" in log or (result.returncode and not empty):
                raise RuntimeError(f"{name}:\n{log}")
            return name, path

        with ThreadPoolExecutor(max_workers=4) as pool:
            paths = dict(pool.map(export, jobs))
        faces = triangles(paths["tray"])
        report = inspect(paths["tray"], [pos_out-neg_out, WIDTH, BAR_TOP])
        swapped = [tuple((p[1],p[0],p[2]) for p in face) for face in faces]
        vertical = [tuple((p[2],p[0],p[1]) for p in face) for face in faces]
        xs = [p[0] for face in faces for p in face]
        assert abs(min(xs)-neg_out)<0.001 and abs(max(xs)-pos_out)<0.001
        report["x_range_mm"] = [round(neg_out, 4), round(pos_out, 4)]

        # Only the unchanged 60 mm foot touches the board.
        inspect(paths["footprint"], [FOOT, WIDTH, 0.01])
        foot = [p[0] for face in triangles(paths["footprint"]) for p in face]
        assert abs(min(foot))<0.001 and abs(max(foot)-FOOT)<0.001
        report["footprint_mm"] = [FOOT, WIDTH]
        # Nothing beneath the overhanging cells; arms start at the cell-bottom height.
        for cy in CY:
            expect_hits(vertical, -1, cy, [])
            expect_hits(vertical, FOOT+1, cy, [])
        for a, b in ARMS:
            # 0.3 mm beyond the foot, clear of the plus mark on the centre arm.
            expect_hits(vertical, -0.3, (a+b)/2, [DECK+0.3+LIFT, ARM_TOP])
            expect_hits(vertical, FOOT+0.3, (a+b)/2, [DECK+0.3+LIFT, ARM_TOP])
        bottoms = [max(AXIS-4, DECK-neg_out), max(AXIS-4, DECK+pos_out-FOOT)]
        for x, bottom in ((neg_out+0.5, bottoms[0]), (pos_out-0.5, bottoms[1])):
            for cy in CY:
                expect_hits(vertical, x, cy+3, [bottom, BAR_TOP])
        report["end_bar_z_mm"] = [[round(b, 4), BAR_TOP] for b in bottoms]
        report["lowest_point_beyond_foot_mm"] = DECK

        # Full-width bars: flat positive face, rounded dimple on each negative lane.
        boss_r = (2.5**2+DIMPLE**2)/(2*DIMPLE)
        for cy in CY:
            expect_hits(faces, cy, AXIS, [neg_out, neg_face+DIMPLE, pos_face, pos_out])
            expect_hits(faces, cy+3, AXIS, [neg_out, neg_face, pos_face, pos_out])
            expect_hits(faces, cy+2, AXIS,
                        [neg_out, neg_face+DIMPLE-boss_r+math.sqrt(boss_r**2-4), pos_face, pos_out])
        for x in (neg_out+0.5, pos_out-0.5):
            expect_hits(swapped, x, AXIS, [0, WIDTH])
        # Tape notches: centre and left (+Y) arms stand 0.6 mm off the bar up to
        # 2.5 mm above the axis; the right arm stays joined to the bar.
        r = math.sqrt(boss_r**2-(boss_r-0.7)**2)  # dimple radius 0.3 mm out from the face
        expect_hits(swapped, neg_face+0.3, AXIS, [*ARMS[0], CY[0]-r, CY[0]+r, CY[1]-r, CY[1]+r])
        expect_hits(swapped, pos_face-0.3, AXIS, ARMS[0])
        expect_hits(swapped, neg_face+1.2, AXIS, [v for arm in ARMS for v in arm])
        expect_hits(swapped, pos_face-1.2, AXIS, [v for arm in ARMS for v in arm])
        for x, sign in ((neg_face+0.3, -1), (pos_face-0.3, 1)):
            for a, b in ARMS[1:]:
                expect_hits(vertical, x, (a+b)/2, [AXIS+2.5, ARM_TOP])
            under = DECK+(x-FOOT if sign>0 else -x)+LIFT
            expect_hits(vertical, x, sum(ARMS[0])/2, [under, ARM_TOP])
        report["arms_y_mm"] = ARMS
        report["tape_notch_mm"] = {"depth": 0.6, "top_above_underside": AXIS+2.5,
                                   "arms": "centre and left (+Y)"}
        report["taped_contact_gap_mm"] = round(pos_plane-neg_plane, 4)
        report["plastic_gap_at_dimple_mm"] = round(pos_face-neg_face-DIMPLE, 4)
        report["nominal_taped_preload_mm"] = round(CELL_L-(pos_plane-neg_plane), 4)

        # Raised polarity marks on the centre arms: minus at -X, plus at +X.
        mid = sum(CY)/2
        neg_mark, pos_mark = neg_face+2.5, pos_face-2.5
        expect_hits(vertical, neg_mark, mid, [DECK-neg_mark+LIFT, MARK_TOP])
        expect_hits(vertical, pos_mark, mid, [DECK+pos_mark-FOOT+LIFT, MARK_TOP])
        expect_hits(vertical, neg_mark+1, mid, [DECK-neg_mark-1+LIFT, ARM_TOP])
        expect_hits(vertical, pos_mark+1, mid, [DECK+pos_mark+1-FOOT+LIFT, MARK_TOP])

        # Clips unchanged; arms join the clip ends at both outer and centre shells.
        shells = [0, 1.6, 19.7, 21.3, 22.1, 23.7, 41.8, 43.4]
        for x in (12, 23.9, 36.1, 48):
            expect_hits(swapped, x, AXIS, shells)
        for x in (1, FOOT-1):
            expect_hits(swapped, x, AXIS, [0, 1.6, 19.7, 23.7, 41.8, 43.4])
        expect_hits(swapped, FOOT/2, AXIS, [])
        openings = []
        for cy in CY:
            for x in (CLIPS[0][1], CLIPS[1][0]):
                profile = [p for face in faces for p in face
                           if abs(p[0]-x)<0.001 and p[2]>AXIS and abs(p[1]-cy)<11]
                opening = (min(p[1] for p in profile if p[1]>cy)
                           -max(p[1] for p in profile if p[1]<cy))
                assert abs(opening-16.5925)<0.005, (cy, x, opening)
                openings.append(round(opening, 4))
        report["lip_opening_mm"] = sorted(set(openings))

        # Thermistor groove as on the open-ended clip.
        slot = FOOT/2
        expect_hits(faces, CY[0]-5, 1.7, [0, slot-1.5, slot+1.5, FOOT])
        expect_hits(swapped, slot, 1.7, [CY[0], WIDTH])
        expect_hits(vertical, slot, CY[0]-5, [0, 1.2])
        expect_hits(vertical, slot, CY[1], [0, DECK])

        for name, _, _ in jobs:
            if name in ("tray", "footprint"):
                continue
            path = paths[name]
            measured = volume(triangles(path)) if path.exists() else 0
            if name.startswith("retention"):
                assert measured > 1, (name, measured)
            elif name == "interference":
                # Plastic behind the tape intentionally overlaps the relaxed cell ends.
                assert 0 < measured < 2*0.2*math.pi*9**2, measured
            else:
                assert measured < 0.001, (name, measured)
            report[name+"_mm3"] = round(measured, 6)
        shutil.copyfile(paths["tray"], TARGET)
        print(TARGET.name, report, flush=True)


if __name__ == "__main__":
    main()
