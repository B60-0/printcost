# Contributing

Thanks for helping improve Print Cost.

## Local Setup

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

## Checks

```bash
make test
make check-web-presets
python3 -m build
```

If you update `src/printcost/data/printers.json`, sync the web demo copy:

```bash
make sync-web-presets
```

## Preset Data

Printer wattage presets should be practical average-runtime estimates, not peak warmup limits. Add source links and choose confidence honestly:

- `high`: official runtime consumption values or repeated measured print-job data.
- `medium`: at least one measurement plus corroborating family/spec context.
- `low`: reasonable estimate where public average-runtime measurements are sparse.
