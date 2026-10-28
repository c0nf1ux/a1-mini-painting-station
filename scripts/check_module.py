#!/usr/bin/env python3
"""Verify a rendered module STL fits the A1 mini bed and (optionally) is
watertight. Thin project-specific wrapper over bambu_print_tools.mesh_check
(shared toolkit: https://github.com/c0nf1ux/bambu-print-tools) - this file
only supplies the A1 mini's 180mm bed, the actual checks live there now."""
import sys

import trimesh

from bambu_print_tools.mesh_check import check_bed_fit, is_watertight

BED_MM = (180.0, 180.0, 180.0)


def check(stl_path, require_watertight=False):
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
    return ok


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: check_module.py <path.stl> [--watertight]")
        sys.exit(2)
    require_watertight = "--watertight" in sys.argv
    sys.exit(0 if check(sys.argv[1], require_watertight) else 1)
