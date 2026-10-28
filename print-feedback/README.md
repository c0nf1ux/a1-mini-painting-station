# Print-feedback loop

Formalizes what was previously an ad-hoc "drop a photo in Downloads and
describe the issue in chat" convention (noted as not-yet-finalized in
earlier project notes) into an actual repo folder.

## How it works

1. After printing a module, drop a photo (or a few, different angles) in
   this folder: `print-feedback/<module-name>_<YYYY-MM-DD>.jpg` - e.g.
   `print-feedback/bottle_row_2026-10-28.jpg`. Multiple shots of the same
   print: suffix `_1`, `_2`, etc.
2. Describe the issue (or "looks great, ship it") in chat, pointing at the
   file.
3. Next session reads the photo(s) plus this repo's own memory/state, then:
   - proposes a `config.scad`/module fix if something's wrong,
   - re-renders + re-checks (`openscad --render` + `scripts/check_module.py`,
     see `docs/AUTOMATION.md`),
   - re-slices via `print-profiles/slice.sh`,
   - sends via `python scripts/send_to_printer.py` (or
     `python -m bambu_print_tools send ...` directly).
4. No OrcaSlicer GUI or VS Code resource contention required anywhere in
   that loop.

## Naming, so old photos stay useful as a record

`<module-name>` matches the actual `.scad` file under `modules/` (e.g.
`bottle_row`, `water_reservoir`), not a free-text description - this keeps
the folder greppable against git history and `docs/PROJECT-SPEC.md`'s
module list.

## Tracked, not gitignored

This repo already tracks `*.png`/image types through Git LFS
(`.gitattributes`) - photos here are kept as a real record of what each
module actually printed like, not scratch files. Use `.jpg`/`.png`
directly; don't bother converting phone photos to anything else first.
