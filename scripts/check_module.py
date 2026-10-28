#!/usr/bin/env python3
"""Verify a rendered module STL: bed fit, watertightness, and (opt-in)
printability checks (overhangs, bridges, wall thickness). Thin
project-specific wrapper over bambu_print_tools.mesh_check (shared
toolkit: https://github.com/c0nf1ux/bambu-print-tools) - this file only
supplies the A1 mini's 180mm bed, the actual checks live there now.

Usage:
    python check_module.py <path.stl> [--watertight]
    python check_module.py <path.stl> --overhangs [45] --bridges [8] --thin-walls 0.8

A bare --overhangs/--bridges uses the shared toolkit's own default angle/
span. --thin-walls needs an explicit floor in mm (no sane default - it
depends on your nozzle, not the printer).
"""
import argparse

import trimesh

from bambu_print_tools.mesh_check import (
    check_bed_fit,
    check_bridges,
    check_overhangs,
    check_wall_thickness,
    is_watertight,
)

BED_MM = (180.0, 180.0, 180.0)


def check(stl_path, require_watertight=False, overhang_deg=None, bridge_mm=None, wall_floor_mm=None):
    mesh = trimesh.load(stl_path)
    x, y, z = mesh.bounding_box.extents
    print(f"{stl_path}: bounding box {x:.1f} x {y:.1f} x {z:.1f} mm")
    ok = True

    for failure in check_bed_fit(mesh, BED_MM):
        print(f"FAIL: {failure}")
        ok = False

    if require_watertight:
        if is_watertight(mesh):
            print("OK: watertight")
        else:
            print("FAIL: not watertight")
            ok = False

    if overhang_deg is not None:
        flagged = check_overhangs(mesh, overhang_deg)
        if flagged:
            print(f"WARN: {len(flagged)} region(s) past {overhang_deg}deg overhang "
                  f"(may need support material):")
            for f in flagged[:10]:
                print(f"       {f['overhang_angle_deg']:.1f}deg, {f['area_mm2']:.1f}mm^2, "
                      f"faces {f['face_indices'][:5]}{'...' if len(f['face_indices']) > 5 else ''}")
        else:
            print(f"OK: no overhangs past {overhang_deg}deg")

    if bridge_mm is not None:
        flagged = check_bridges(mesh, bridge_mm)
        if flagged:
            print(f"WARN: {len(flagged)} likely unsupported bridge(s) past {bridge_mm}mm "
                  f"(heuristic, not a void ray-cast - see mesh_check.check_bridges docstring):")
            for f in flagged[:10]:
                print(f"       {f['span_mm']:.1f}mm span, faces {f['face_indices'][:5]}"
                      f"{'...' if len(f['face_indices']) > 5 else ''}")
        else:
            print(f"OK: no bridges past {bridge_mm}mm")

    if wall_floor_mm is not None:
        result = check_wall_thickness(mesh, wall_floor_mm)
        if result["thin_face_count"]:
            print(f"WARN: {result['thin_face_count']}/{result['faces_checked']} face(s) "
                  f"thinner than {wall_floor_mm}mm (min found: {result['min_thickness_mm']:.3f}mm)")
        else:
            print(f"OK: all faces at or above {wall_floor_mm}mm "
                  f"(min found: {result['min_thickness_mm']:.3f}mm)")

    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stl_path")
    parser.add_argument("--watertight", action="store_true")
    parser.add_argument("--overhangs", nargs="?", type=float, const=45.0, default=None, metavar="DEG")
    parser.add_argument("--bridges", nargs="?", type=float, const=8.0, default=None, metavar="MM")
    parser.add_argument("--thin-walls", type=float, default=None, dest="thin_walls", metavar="FLOOR_MM")
    args = parser.parse_args()

    ok = check(
        args.stl_path,
        require_watertight=args.watertight,
        overhang_deg=args.overhangs,
        bridge_mm=args.bridges,
        wall_floor_mm=args.thin_walls,
    )
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
