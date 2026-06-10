.PHONY: test build install-dev web sync-web-presets check-web-presets

test:
	PYTHONPATH=src python3 -m unittest

build:
	python3 -m build

install-dev:
	python3 -m pip install -e .

web:
	python3 -m http.server 8080

sync-web-presets:
	python3 tools/sync_web_presets.py

check-web-presets:
	python3 tools/check_web_presets.py
