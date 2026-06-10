"""Copy packaged printer presets into the static web demo."""

import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "printcost" / "data" / "printers.json"
TARGET = ROOT / "web" / "printers.json"


def main():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise SystemExit("Preset source must be a JSON list.")
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    print("Synced %s presets to %s" % (len(data), TARGET.relative_to(ROOT)))


if __name__ == "__main__":
    main()
