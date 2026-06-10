"""Fail if the static web demo preset copy is stale."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "printcost" / "data" / "printers.json"
TARGET = ROOT / "web" / "printers.json"


def main():
    if SOURCE.read_bytes() != TARGET.read_bytes():
        raise SystemExit(
            "web/printers.json is stale. Run: python3 tools/sync_web_presets.py"
        )
    print("web/printers.json is in sync.")


if __name__ == "__main__":
    main()
