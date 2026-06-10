<div align="center">

# Print Cost

Clean CLI and web demo for estimating the real cost of 3D prints.

```bash
printcost --grams 82 --hours 5.5 --printer prusa-mk4s
```

![Python](https://img.shields.io/badge/python-3.9%2B-2f6f5e)
![License](https://img.shields.io/badge/license-MIT-2f6f5e)

<img src="docs/assets/printcost-tui.svg" alt="Print Cost TUI preview" width="860">

</div>

## Install

Install from GitHub with `pipx`:

```bash
pipx install git+https://github.com/B60-0/printcost.git
```

Or with `uv`:

```bash
uv tool install git+https://github.com/B60-0/printcost.git
```

Local development install:

```bash
git clone https://github.com/B60-0/printcost.git
cd printcost
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

## Use

Wizard TUI:

```bash
printcost
```

It walks through grams, filament price, electricity, print time, and printer wattage. Printer selection uses numbered brand/model options, and Enter accepts saved defaults where available.

Quick estimates:

```bash
printcost --grams 82
printcost --grams 82 --filament 24
printcost --grams 82 --hours 5h30m --printer bambu-x1c
printcost --grams 82 --hours 5.5 --printer prusa-mk4s
printcost --grams 82 --hours 5.5 --kwh 0.14 --watts 120
printcost --grams 82 --json
```

Example:

```text
Print Cost Estimate
Filament:       82g x $20.00/kg             $1.64
Electricity:    5.5h x 120W x $0.14/kWh     $0.09
------------------------------------------------
Total cost                              $1.73
```

## Settings

```bash
printcost settings show
printcost settings set filament 25
printcost settings set electricity true
printcost settings set kwh 0.14
printcost settings printer
```

Settings live in `~/.config/printcost/config.json` on macOS/Linux.

## Printers

```bash
printcost printers
printcost printers show prusa-mk4s
printcost printers set
```

Includes Bambu Lab and Prusa presets. Preset wattage values are practical estimates, with notes in [`docs/printer-power-notes.md`](docs/printer-power-notes.md).

## Web Demo

The CLI and web demo are separate. To run the static demo locally:

Public demo:

```text
https://b60-0.github.io/printcost/web/
```

Local demo:

```bash
python3 -m http.server 8080
```

Open:

```text
http://localhost:8080/web/
```

## Development

```bash
make test
make check-web-presets
python3 -m build
```

If printer presets change:

```bash
make sync-web-presets
```

## License

MIT
