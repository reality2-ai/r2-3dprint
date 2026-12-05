#!/usr/bin/env python3
"""Export the open-ended two-cell cradle for cells soldered to their wiring.

Checks the mesh, raised platform, clips, thermistor groove and open ends.
Overall length must stay below the shortest reported cell (64 mm).
Geometry only: grip, axial restraint and soldered joints are not assessed.
"""
from concurrent.futures import ThreadPoolExecutor
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from build import inspect, triangles, volume
from build_protected_cradle import axial_crossings

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/open_end_snap_cradle.scad"
CELLS = 2
LENGTH, WIDTH, HEIGHT = 60, 43.4, 16.6002
SHORTEST_CELL = 64  # reported short cell; the protected cell is 69 mm
CLIPS = [[0, 24], [36, 60]]
SLOT_X = LENGTH/2
PITCH = 22.1
CY = [10.65+i*PITCH for i in range(CELLS)]
CZ = 12.2  # cell axis above the printed mounting underside
MANIFOLD_WARNINGS = (
    "WARNING: Object may not be a valid 2-manifold and may need repair!",
    "EXPORT-WARNING: Exported object may not be a valid 2-manifold and may need repair")


def expect_hits(faces, y, z, expected):
    hits = axial_crossings(faces, y, z)
    assert len(hits) == len(expected) and all(abs(a-b)<0.005 for a,b in zip(hits, expected)), (hits, expected)
    return hits


def main():
    env = os.environ.copy()
    env.setdefault("QT_QPA_PLATFORM", "offscreen")
    # (name, part, extra defines); retention is probed one lane at a time.
    jobs = [("tray", "tray", ()), ("through-clearance", "through-clearance", ()),
            ("footprint", "footprint", ()),
            ("thermistor-clearance", "thermistor-clearance", ())]
    jobs += [(f"retention-{i}", "retention", ("-D", f"probe_cell={i}")) for i in range(CELLS)]
    with tempfile.TemporaryDirectory(prefix="open-end-cradle-") as temp:
        def export(job):
            name, part, extra = job
            path = Path(temp) / f"{name}.stl"
            result = subprocess.run(
                [os.environ.get("OPENSCAD", "openscad"), "-o", str(path),
                 "-D", f'part="{part}"', "-D", f"cells={CELLS}", *extra, str(SOURCE)],
                capture_output=True, text=True, env=env)
            log = result.stdout+result.stderr
            empty = "Current top level object is empty" in log
            # A cell tangent to its flat floor can leave zero-volume faces.
            if part == "through-clearance":
                for warning in MANIFOLD_WARNINGS:
                    log = log.replace(warning, "")
            if "ERROR:" in log or "WARNING:" in log or (result.returncode and not empty):
                raise RuntimeError(log)
            return name, path

        with ThreadPoolExecutor(max_workers=3) as pool:
            paths = dict(pool.map(export, jobs))
        faces = triangles(paths["tray"])
        report = inspect(paths["tray"], [LENGTH, WIDTH, HEIGHT])
        swapped = [tuple((p[1],p[0],p[2]) for p in face) for face in faces]
        vertical = [tuple((p[2],p[0],p[1]) for p in face) for face in faces]
        xs = [p[0] for face in faces for p in face]
        assert abs(min(xs))<0.001 and abs(max(xs)-LENGTH)<0.001
        assert LENGTH < SHORTEST_CELL, "The clip must not be longer than the batteries"
        report["shorter_than_shortest_cell_mm"] = round(SHORTEST_CELL-LENGTH, 4)

        # Raised platform: flat full-length foot, 1.4 mm thicker than the plain floor.
        inspect(paths["footprint"], [LENGTH, WIDTH, 0.01])
        foot = [p[0] for face in triangles(paths["footprint"]) for p in face]
        assert abs(min(foot))<0.001 and abs(max(foot)-LENGTH)<0.001
        for x in (0.3, 50, LENGTH-0.3):
            expect_hits(vertical, x, 21.7, [0, 3.2])        # platform plus floor, end to end
        report["footprint_mm"] = [LENGTH, WIDTH]
        report["platform_plus_floor_mm"] = 3.2
        report["overhang_mm"] = 0

        # No ends: nothing crosses any lane's full bore, from end to end.
        for cy in CY:
            expect_hits(faces, cy, CZ, [])
            for k in range(12):
                a = math.radians(30*k)
                expect_hits(faces, cy+8.9*math.cos(a), CZ+8.9*math.sin(a), [])
        report["open_ends"] = True

        # Clips: independent arms on every lane, both stations, with the 25-degree throat.
        walls = [0, 1.6, 19.7, 21.3, 22.1, 23.7, 41.8, 43.4]
        for a, b in CLIPS:
            for x in (a+0.1, (a+b)/2, b-0.1):
                expect_hits(swapped, x, CZ, walls)
        for x in (CLIPS[0][1]+0.1, LENGTH/2, CLIPS[1][0]-0.1):  # bare deck between the sections
            expect_hits(swapped, x, CZ, [])
        report["clip_x_ranges_mm"] = CLIPS
        openings = []
        for cy in CY:
            for x in (CLIPS[0][1], CLIPS[1][0]):
                profile = [p for face in faces for p in face
                           if abs(p[0]-x)<0.001 and p[2]>CZ and abs(p[1]-cy)<PITCH/2]
                opening = (min(p[1] for p in profile if p[1]>cy)
                           -max(p[1] for p in profile if p[1]<cy))
                assert abs(opening-16.5925)<0.005, (cy, x, opening)
                openings.append(round(opening, 4))
        report["lip_opening_mm"] = sorted(set(openings))

        # Thermistor groove as on the wired holder: 3.6 mm along X at midlength,
        # from the -Y edge to the first cell's centreline, 2 mm deep, 1.2 mm floor.
        expect_hits(faces, CY[0]-5, 1.7, [0, SLOT_X-1.8, SLOT_X+1.8, LENGTH])
        expect_hits(swapped, SLOT_X, 1.7, [CY[0], WIDTH])
        expect_hits(vertical, SLOT_X, CY[0]-5, [0, 1.2])
        expect_hits(vertical, SLOT_X, CY[0]+0.05, [0, 3.2])
        expect_hits(vertical, SLOT_X-1.85, CY[0]-5, [0, 3.2])
        expect_hits(vertical, SLOT_X+1.85, CY[0]-5, [0, 3.2])
        expect_hits(vertical, SLOT_X, CY[1], [0, 3.2])      # second lane keeps a full floor
        report["thermistor_slot_x_mm"] = SLOT_X
        report["thermistor_slot_y_extent_mm"] = [0, CY[0]]
        report["thermistor_slot_w_l_depth_mm"] = [3.6, CY[0], 2]
        report["thermistor_floor_mm"] = 1.2

        for name, _, _ in jobs:
            if name in ("tray", "footprint"):
                continue
            path = paths[name]
            measured = volume(triangles(path)) if path.exists() else 0
            if name.startswith("retention"):
                assert measured > 1, (name, measured)
            else:
                assert measured < 0.001, (name, measured)
            report[name+"_mm3"] = round(measured, 6)
        report["cell_axis_above_underside_mm"] = CZ
        report["cell_top_above_underside_mm"] = 21.2
        target = ROOT / "stl/battery-2-open-end-tray.stl"
        shutil.copyfile(paths["tray"], target)
        print(target.name, report, flush=True)
        print("Open ends: cell length is not constrained and nothing restrains cells axially.")


if __name__ == "__main__":
    main()
