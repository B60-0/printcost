"""Printer preset loading and lookup."""

import json
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from typing import List


@dataclass
class PrinterPreset:
    id: str
    brand: str
    family: str
    display_name: str
    estimated_average_watts: float
    confidence: str
    aliases: List[str]
    notes: str
    sources: List[str]


@lru_cache(maxsize=1)
def load_printers():
    with resources.open_text("printcost.data", "printers.json", encoding="utf-8") as handle:
        raw = json.load(handle)
    return [PrinterPreset(**item) for item in raw]


def find_printer(identifier):
    if not identifier:
        return None
    wanted = str(identifier).strip().lower()
    for printer in load_printers():
        names = [printer.id.lower()] + [alias.lower() for alias in printer.aliases]
        if wanted in names:
            return printer
    return None


def printer_ids():
    return [printer.id for printer in load_printers()]


def printer_brands():
    return _unique(printer.brand for printer in load_printers())


def printer_families(brand):
    wanted = _normalize(brand)
    return _unique(
        printer.family
        for printer in load_printers()
        if _normalize(printer.brand) == wanted
    )


def printers_for(brand=None, family=None):
    printers = load_printers()
    if brand:
        wanted_brand = _normalize(brand)
        printers = [
            printer
            for printer in printers
            if _normalize(printer.brand) == wanted_brand
        ]
    if family:
        wanted_family = _normalize(family)
        printers = [
            printer
            for printer in printers
            if _normalize(printer.family) == wanted_family
        ]
    return printers


def require_printer(identifier):
    printer = find_printer(identifier)
    if not printer:
        raise ValueError(
            "Unknown printer '%s'. Try one of: %s"
            % (identifier, ", ".join(printer_ids()))
        )
    return printer


def _normalize(value):
    return str(value or "").strip().lower()


def _unique(values):
    seen = set()
    unique_values = []
    for value in values:
        key = _normalize(value)
        if key and key not in seen:
            unique_values.append(value)
            seen.add(key)
    return unique_values
