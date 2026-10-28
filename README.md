# A1 Mini Modular Painting Station

Parametric OpenSCAD modules for a mini-figure painting station, sized to
actually fit the Bambu A1 mini's 180×180×180mm bed - the plate-size gap most
existing "modular art station" designs on MakerWorld/Printables don't
account for. Six connector-compatible modules (bottle row, water reservoir,
wet holder, scrubber insert, marker holders, handle dock) join through one
shared dovetail edge profile, so pieces printed separately, on separate
plates, still assemble into one continuous bench setup.

See [`docs/PROJECT-SPEC.md`](docs/PROJECT-SPEC.md) for the full design and
[`docs/PUBLISH-CHECKLIST.md`](docs/PUBLISH-CHECKLIST.md) for what has to be
true before any module ships publicly.

## Printer automation + mesh checks

`scripts/send_to_printer.py`, `print-profiles/flatten.py`, and
`scripts/check_module.py` are thin wrappers over a separate shared
package, [bambu-print-tools](https://github.com/c0nf1ux/bambu-print-tools)
(FTP send, MQTT live-status/start-print, OrcaSlicer preset flattening,
mesh sanity checks). Install it first:

```bash
pip install -e ../bambu-print-tools
```

See [`docs/AUTOMATION.md`](docs/AUTOMATION.md) for the full pipeline.

## Print feedback

Drop photos of real prints in [`print-feedback/`](print-feedback/) - see
that folder's README for the naming convention and what happens next.

## License

MIT for the shared connector library and parameter template (`lib/`,
`config.scad`). CC BY-NC-SA 4.0 for the module designs (`modules/`). See
[`LICENSE`](LICENSE) and [`LICENSE-MODULES.md`](LICENSE-MODULES.md).
