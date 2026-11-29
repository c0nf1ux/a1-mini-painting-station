# Print pipeline automation

Why this exists: running OrcaSlicer's GUI alongside VS Code on this machine
makes both crawl. The goal is to get a sliced file onto the A1 mini and
printing without ever opening the OrcaSlicer window, so slicing/iteration
can happen entirely from the CLI/editor side.

**The FTP/MQTT mechanics behind Stage 1 and Stage 2 below now live in a
separate shared package,
[bambu-print-tools](https://github.com/c0nf1ux/bambu-print-tools), so
other printer-adjacent projects (print-scale-guard, future modules) don't
each reimplement the same FTPS/MQTTS client. `scripts/send_to_printer.py`
and `print-profiles/flatten.py` in this repo are now thin wrappers over
it - this project supplies only the printer config / overrides.json, the
actual logic is in the shared package. Install it with
`pip install -e ../bambu-print-tools` (adjust the path once it's cloned
wherever you keep it) before running anything in this doc.**

Deliberately not an MCP server - see that package's README for why. Every
command below is a short-lived process, not a standing integration.

## Setup (one-time)

Create `scripts/printer_config.local.json` (gitignored - never commit real
credentials to this public repo):

```json
{
  "ip": "192.168.0.54",
  "access_code": "XXXXXXXX",
  "ftp_port": 990,
  "mqtt_port": 8883,
  "serial": "XXXXXXXXXXXXXXX"
}
```

- **IP**: printer's Settings -> Network screen.
- **Access Code**: same screen, requires **Developer Mode** enabled in
  Settings -> General first (newer Bambu firmware hides it otherwise; this
  does not disable cloud/Handy, they run in parallel with LAN access).

## Stage 1 - done (2026-09-10): send-only

`scripts/send_to_printer.py` uploads a sliced `.3mf`/`.gcode` straight to
the printer's onboard storage over **implicit FTPS** (port 990, user
`bblp`, password = Access Code) - the same mechanism OrcaSlicer's own
"Send" button uses under the hood (confirmed by inspecting its FTP URL in
the app's debug log). No GUI involved.

```
python scripts/send_to_printer.py path/to/file.3mf   # upload
python scripts/send_to_printer.py --list              # list files on printer, no upload
```

After upload, pick the file from **Print Files** on the printer's own
touchscreen and start it manually.

Cert verification is intentionally disabled for this one connection -
Bambu printers use a self-signed cert locally with no real CA, and the
Access Code (not cert trust) is the actual auth boundary. See the comment
in `send_to_printer.py` before copying this pattern anywhere else.

## Stage 2 - auto-start (built 2026-10-28, command accepted by the printer 2026-11-29)

Bambu printers accept a `project_file` command over MQTTS (port 8883, same
`bblp`/Access Code auth) that starts a print from a file already on the
printer's storage - this is the exact command OrcaSlicer sent, captured
directly from its debug log on 2026-09-10:

```json
{"print": {"command": "project_file", "file": "connector_stubs.gcode.3mf",
"param": "Metadata/plate_1.gcode", "url": "ftp://connector_stubs.gcode.3mf",
"use_ams": false, ...}}
```

That capture was truncated (the `...`). Implemented in
`bambu_print_tools.mqtt_client.build_start_print_payload`/`start_print`.

On 2026-11-29 this A1 mini (LAN mode, Developer Mode on) accepted the
unchanged payload: it replied `result: success`, went from `PREPARE` to
`RUNNING`, and began printing a file sent with Stage 1. Not covered by that
test:

- The command was sent with `mqtt_client.start_print` from a script that
  read the reply. The `start-print` subcommand below hasn't been run against
  the printer and doesn't read the reply.
- The AMS (`--use-ams`) is untested.

Before starting, make sure the plate is clear and the printer is idle with
no faults. Then:

```bash
python -m bambu_print_tools start-print scripts/printer_config.local.json <name>.gcode.3mf
python -m bambu_print_tools monitor scripts/printer_config.local.json
```

Use `monitor` to confirm the print started. If the printer ignores or
rejects the command, re-capture the full, untruncated command from a
slicer's debug log while it starts a real print and extend that function -
don't guess additional fields without a real capture to verify against.

`monitor` also knows the printer's reported `gcode_state` on first connect
is its LAST STORED state, not necessarily live (it can be stale `FAILED`
from a previous, already-ended job) - it won't report a real end-of-job
signal until it's actually observed `RUNNING` first in that session.

`monitor` needs bambu-print-tools from 2026-11-29 or later. Older copies exit
at once with no output. It waits up to 10 seconds for the printer to
acknowledge the connection and exits with an error if it doesn't; a stale
Access Code is one thing to check (it can change when LAN mode is toggled).

## Known gotcha this automation sidesteps

**Closing OrcaSlicer while a print is running via its own "Send" flow
aborts the print** - confirmed directly (2026-09-10: closed the app at 31%
complete, print stopped on the printer, 5g filament used). This doesn't
apply to prints started from the touchscreen or via the Stage 2 MQTT
command - on 2026-11-29 the print kept running after the script that sent
the command disconnected. See project memory for the full incident writeup.

## Slicing (CLI, no GUI)

Use the wrapper:

```bash
./print-profiles/slice.sh print-ready/bottle_row.stl
```

It flattens the stock Bambu presets (the CLI does not resolve their
`inherits` chains - it silently substitutes program defaults), applies
this project's corrections from `print-profiles/overrides.json`, and
slices with the nozzle-specific machine preset (`Bambu Lab A1 mini 0.4
nozzle.json`, not the bare model file, which errors on `--load-settings`).

**Why this replaced the raw CLI recipe:** bottle_row test print #1
(2026-09-10) failed - the raw recipe's slice ran the bed at 35 °C on a
plate that needs 65 °C and added no brim, so a 135 mm PLA slab peeled off
at ~6 mm and spaghetti'd. Full post-mortem and the corrected settings:
`print-profiles/README.md`.
