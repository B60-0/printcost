"""User settings for Print Cost."""

import json
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict

from .calculator import DEFAULT_ELECTRICITY_PRICE, DEFAULT_FILAMENT_PRICE


class ConfigError(ValueError):
    """Raised when the local config cannot be loaded or updated."""


@dataclass
class Settings:
    filament_price_per_kg: float = DEFAULT_FILAMENT_PRICE
    include_electricity: bool = False
    electricity_price_per_kwh: float = DEFAULT_ELECTRICITY_PRICE
    selected_printer: str = ""
    manual_watts: float = 0.0
    currency_symbol: str = "$"
    failure_rate_percent: float = 0.0
    markup_percent: float = 0.0
    machine_hourly: float = 0.0
    labor_cost: float = 0.0
    tax_percent: float = 0.0

    @classmethod
    def from_dict(cls, data):
        settings = cls()
        for key in asdict(settings).keys():
            if key in data:
                setattr(settings, key, data[key])
        settings.filament_price_per_kg = _float(settings.filament_price_per_kg, "filament")
        settings.include_electricity = _bool(settings.include_electricity, "electricity")
        settings.electricity_price_per_kwh = _float(settings.electricity_price_per_kwh, "kwh")
        settings.manual_watts = _float(settings.manual_watts, "watts")
        settings.failure_rate_percent = _float(settings.failure_rate_percent, "failure rate")
        settings.markup_percent = _float(settings.markup_percent, "markup")
        settings.machine_hourly = _float(settings.machine_hourly, "machine hourly")
        settings.labor_cost = _float(settings.labor_cost, "labor")
        settings.tax_percent = _float(settings.tax_percent, "tax")
        settings.selected_printer = str(settings.selected_printer or "")
        settings.currency_symbol = str(settings.currency_symbol or "$")
        return settings

    def to_dict(self):
        return asdict(self)


SETTING_ALIASES = {
    "filament": "filament_price_per_kg",
    "filament-price": "filament_price_per_kg",
    "filament_price": "filament_price_per_kg",
    "filament_price_per_kg": "filament_price_per_kg",
    "electricity": "include_electricity",
    "include-electricity": "include_electricity",
    "include_electricity": "include_electricity",
    "kwh": "electricity_price_per_kwh",
    "electricity-price": "electricity_price_per_kwh",
    "electricity_price_per_kwh": "electricity_price_per_kwh",
    "printer": "selected_printer",
    "selected-printer": "selected_printer",
    "selected_printer": "selected_printer",
    "watts": "manual_watts",
    "manual-watts": "manual_watts",
    "manual_watts": "manual_watts",
    "currency": "currency_symbol",
    "currency-symbol": "currency_symbol",
    "failure": "failure_rate_percent",
    "failure-rate": "failure_rate_percent",
    "failure_rate": "failure_rate_percent",
    "markup": "markup_percent",
    "markup-percent": "markup_percent",
    "markup_percent": "markup_percent",
    "machine-hourly": "machine_hourly",
    "machine": "machine_hourly",
    "machine_hourly": "machine_hourly",
    "labor": "labor_cost",
    "labor-cost": "labor_cost",
    "labor_cost": "labor_cost",
    "tax": "tax_percent",
    "tax-rate": "tax_percent",
    "tax_percent": "tax_percent",
}


def config_path():
    explicit = os.environ.get("PRINTCOST_CONFIG")
    if explicit:
        return Path(explicit).expanduser()

    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA")
        if base:
            return Path(base) / "printcost" / "config.json"

    base = os.environ.get("XDG_CONFIG_HOME")
    if base:
        return Path(base).expanduser() / "printcost" / "config.json"

    return Path.home() / ".config" / "printcost" / "config.json"


def load_settings(path=None):
    path = Path(path) if path else config_path()
    if not path.exists():
        return Settings()

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError("Config file is not valid JSON: %s" % exc)

    if not isinstance(data, dict):
        raise ConfigError("Config file must contain a JSON object.")
    return Settings.from_dict(data)


def save_settings(settings, path=None):
    path = Path(path) if path else config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(settings.to_dict(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return path


def update_setting(settings, key, raw_value):
    canonical = SETTING_ALIASES.get(key.strip().lower())
    if not canonical:
        valid = ", ".join(sorted(SETTING_ALIASES.keys()))
        raise ConfigError("Unknown setting '%s'. Valid settings: %s" % (key, valid))

    value = _coerce_setting_value(canonical, raw_value)
    setattr(settings, canonical, value)
    return canonical, value


def _coerce_setting_value(canonical, raw_value):
    if canonical == "include_electricity":
        return parse_bool(raw_value)
    if canonical in ("selected_printer", "currency_symbol"):
        text = str(raw_value).strip()
        if text.lower() in ("none", "off", "clear"):
            return ""
        if canonical == "currency_symbol" and not text:
            return "$"
        return text
    value = _float(raw_value, canonical.replace("_", " "))
    if value < 0:
        raise ConfigError("%s cannot be negative." % canonical.replace("_", " "))
    return value


def parse_bool(value):
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in ("1", "true", "t", "yes", "y", "on"):
        return True
    if text in ("0", "false", "f", "no", "n", "off"):
        return False
    raise ConfigError("Use true/false, yes/no, or on/off for boolean settings.")


def _bool(value, name):
    try:
        return parse_bool(value)
    except ConfigError as exc:
        raise ConfigError("%s: %s" % (name, exc))


def _float(value, name):
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ConfigError("%s must be a number." % name)


def settings_for_display(settings):
    data = settings.to_dict()
    display = {
        "filament": data["filament_price_per_kg"],
        "electricity": data["include_electricity"],
        "kwh": data["electricity_price_per_kwh"],
        "printer": data["selected_printer"] or "(none)",
        "watts": data["manual_watts"] or "(none)",
        "currency": data["currency_symbol"],
        "failure_rate": data["failure_rate_percent"],
        "markup": data["markup_percent"],
        "machine_hourly": data["machine_hourly"],
        "labor": data["labor_cost"],
        "tax": data["tax_percent"],
    }
    return display
