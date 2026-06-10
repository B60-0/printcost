.PHONY: test build install-dev web sync-web-presets check-web-presets screenshot
PYTHON ?= python3

test:
	PYTHONPATH=src $(PYTHON) -m unittest

build:
	$(PYTHON) -m build

install-dev:
	$(PYTHON) -m pip install -e .

web:
	$(PYTHON) -m http.server 8080

sync-web-presets:
	$(PYTHON) tools/sync_web_presets.py

check-web-presets:
	$(PYTHON) tools/check_web_presets.py

screenshot:
	PYTHONPATH=src $(PYTHON) tools/render_tui_preview.py
