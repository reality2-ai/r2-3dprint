"""Regenerate and gauge the R16 base variants and service-end fit sample."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

import trimesh as tm

import build as b
import compact as c

OUTPUT = b.STL / "case"
PARTS = ("port-test", "base", "base-four", "base-b14")


def check_usb(wall):
    # Gauge both limits. A larger hole passes the thread test but loses the seat.
    b.clear(wall, b.end_axis(b.cylinder(11.38,70,84),18.5,18.5,-1), "GA8005-1 bore")
    land = tm.boolean.difference([b.cylinder(21.95,c.SERVICE_FACE-2.69,c.SERVICE_FACE-.01),
                                  b.cylinder(11.45,73,79)])
    b.filled(wall,b.end_axis(land,18.5,18.5,-1),"USB continuous 2.7 mm land")


def check_service(wall, link):
    sockets = [(18.5, 22)]
    if not link:
        # Test solid material across both omitted apertures within the wall draft.
        b.filled(wall, b.end_axis(b.cylinder(21, 75.4, 76.8), -18.5, 18.5, -1), "closed RJ45")
        b.filled(wall, b.end_axis(b.cylinder(7, 75.4, 77), -12.25, 49.5), "closed Wi-Fi")
    else:
        sockets.append((-18.5, 30))
        ring = c.annulus(29.95, 20.9, c.SERVICE_FACE-2.69, c.SERVICE_FACE-.01)
        b.filled(wall, b.end_axis(ring, -18.5, 18.5, -1), "RJ45 continuous 2.7 mm land")
        # Gauge the D flat as well as the round part of the panel hole.
        plug = b.end_axis(b.cylinder(20.70, 70, 84), -18.5, 18.5, -1)
        plug = tm.boolean.difference([plug, b.box([6, 16, 24], [-6.55, -77, 18.5])])
        b.clear(wall, plug, "sensor socket")
        b.filled(wall, b.box([.9, 2.5, 2], [-8.9, -c.SERVICE_FACE+1.35, 18.5]), "sensor flat")
    check_usb(wall)
    for x, diameter in sockets:
        b.clear(wall, b.end_axis(b.cylinder(diameter, c.SERVICE_FACE+.01, 140), x, 18.5, -1),
                "plug withdrawal")
        b.clear(wall, b.end_axis(b.cylinder(diameter, 73, c.SERVICE_FACE-2.71), x, 18.5, -1),
                "rear relief")


def check(part, mesh):
    if not mesh.is_volume or mesh.body_count != 1:
        raise ValueError(f"{part} must be a single closed solid")
    wall = mesh.copy()
    if part == "port-test":
        wall.apply_translation([0, -c.SERVICE_FACE, 0])
    check_service(wall, link=part != "base-b14")
    if part == "port-test":
        return
    b.filled(wall, b.box([3, 1, 3], [-20, -76, 49.5]), "closed M8 position")
    b.filled(wall, b.end_axis(b.cylinder(12.4, 76.6, 77.4), 2, 44.8), "closed antenna wall")
    b.clear(wall, b.end_axis(b.cylinder(6.4, 70, 85), 20, 49.5), "LoRa bore")
    b.clear(wall,c.gland(c.SOLAR),"solar PG7")
    for xy in c.ENTRIES:
        if xy == c.SOLAR or part == "base-four":
            b.clear(wall, b.cylinder(12.76, -1, 3, *xy), "floor bore")
        else:
            b.filled(wall, b.cylinder(16.7, .36, 1.999, *xy), "solid floor pad")
    for x, y in c.LID_CLAMPS:
        b.clear(wall, b.cylinder(6.1, -25, c.RIM-9, x, y), "lid driver")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--slice", action="store_true", help="Build H2S ASA projects with Bambu Studio")
    args = parser.parse_args()
    # Flatpak cannot see the host /tmp directory.
    with TemporaryDirectory(dir=Path.home() if args.slice else None) as tmp:
        work = Path(tmp)
        for part in PARTS:
            filename = part + ".stl"
            src = OUTPUT / filename
            if not args.check_only:
                src = work / filename
                subprocess.run([os.getenv("OPENSCAD", "openscad"), "--hardwarnings", "-o", src,
                                "-D", f'part="{part}"', b.ROOT / "src/sensor_box.scad"], check=True)
            mesh = tm.load_mesh(src)
            check(part, mesh)
            print(part, "passed")
            if not args.check_only:
                mesh.export(src)
        if not args.check_only:
            OUTPUT.mkdir(exist_ok=True)
            for part in PARTS:
                shutil.copyfile(work / (part + ".stl"), OUTPUT / (part + ".stl"))
        if args.slice:
            import h2s
            location = subprocess.check_output(["flatpak", "info", "--show-location", h2s.APP], text=True)
            profiles = Path(location.strip()) / "files/share/BambuStudio/profiles/BBL"
            dest = b.ROOT / "print/h2s/r16"
            dest.mkdir(exist_ok=True)
            for part in PARTS:
                name = c.FILES[part]
                shutil.copyfile(OUTPUT / (part + ".stl"), work / (name + ".stl"))
                project = work / name / (name + ".3mf")
                h2s.write_project(project.parent, profiles, work, name, False)
                h2s.verify(project, work, profiles)
                print(h2s.inspect_slice(project.parent, name))
                shutil.copyfile(project, dest / project.name)


if __name__ == "__main__":
    main()
