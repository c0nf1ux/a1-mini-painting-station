#!/usr/bin/env python
"""Flatten an OrcaSlicer preset + its full `inherits` chain into one
standalone JSON, applying this project's corrections from overrides.json.

Thin project-specific wrapper over bambu_print_tools.slicer (shared
toolkit: https://github.com/c0nf1ux/bambu-print-tools) - the actual
inherits-resolution logic (and why it's needed at all - the OrcaSlicer CLI
doesn't reliably follow `inherits` chains on its own) lives there now.
This file only supplies this printer's profile root and this project's
overrides.json.

Usage:
  python flatten.py process  "0.20mm Standard @BBL A1M"  out/process.json
  python flatten.py filament "Generic PLA @BBL A1M"      out/filament.json
"""
import json
import os
import sys

from bambu_print_tools.slicer import write_flat_preset

PROFILE_ROOT = r"C:\Program Files\OrcaSlicer\resources\profiles"


def main():
    kind, name, out_path = sys.argv[1], sys.argv[2], sys.argv[3]

    ov_file = os.path.join(os.path.dirname(__file__), "overrides.json")
    overrides = {}
    if os.path.exists(ov_file):
        overrides = json.load(open(ov_file, encoding="utf-8")).get(kind, {})

    try:
        flat = write_flat_preset(PROFILE_ROOT, kind, name, out_path, overrides)
    except ValueError as e:
        sys.exit(
            f"{e} - pass the stock 'Bambu Lab A1 mini 0.4 nozzle.json' "
            "directly instead"
        )
    if overrides:
        print(f"  applied {len(overrides)} override(s): {', '.join(overrides)}")
    print(f"  wrote {out_path} ({len(flat)} keys)")


if __name__ == "__main__":
    main()
