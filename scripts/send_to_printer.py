"""Upload a sliced .3mf/.gcode file directly to the Bambu A1 mini over LAN
FTPS, bypassing OrcaSlicer's GUI. Thin project-specific wrapper over
bambu_print_tools.ftp_client (shared toolkit:
https://github.com/c0nf1ux/bambu-print-tools) - this file only supplies
this project's config path. For live monitoring or starting a print
already on the printer, use the toolkit's CLI directly:

    python -m bambu_print_tools monitor scripts/printer_config.local.json
    python -m bambu_print_tools start-print scripts/printer_config.local.json <name>.gcode.3mf

Credentials come from scripts/printer_config.local.json (gitignored - never
commit real IP/Access Code to this public repo). Get the Access Code from
the printer's Settings -> Network screen (Developer Mode must be on).

Usage:
    python scripts/send_to_printer.py <path-to-file.3mf>
    python scripts/send_to_printer.py --list   # just list files on the printer, no upload
"""

import argparse
import sys
from pathlib import Path

from bambu_print_tools import ftp_client
from bambu_print_tools.config import load_config

CONFIG_PATH = Path(__file__).parent / "printer_config.local.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", help="Local .3mf/.gcode file to upload")
    parser.add_argument("--list", action="store_true", help="List files on the printer and exit")
    args = parser.parse_args()

    if not args.file and not args.list:
        parser.error("Provide a file to upload, or pass --list")

    config = load_config(CONFIG_PATH)
    print(f"Connecting to {config['ip']}:{config.get('ftp_port', 990)} (implicit FTPS)...")
    ftp = ftp_client.connect(config)
    print("Connected and authenticated.")

    if args.list:
        for line in ftp_client.list_files(ftp):
            print(line)
        ftp.quit()
        return

    local_path = Path(args.file)
    if not local_path.exists():
        sys.exit(f"File not found: {local_path}")

    print(f"Uploading {local_path.name} ({local_path.stat().st_size} bytes)...")
    ftp_client.upload(ftp, local_path)
    try:
        ftp.close()  # not quit() - control channel is desynced post-upload
    except Exception:
        pass

    print("Verifying on a fresh connection...")
    ftp_client.verify_upload(config, local_path)
    print("Upload verified. Select it from Print Files on the printer's touchscreen,")
    print("or run 'python -m bambu_print_tools start-print' to begin it over MQTT.")


if __name__ == "__main__":
    main()
