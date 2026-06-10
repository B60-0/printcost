"""Terminal formatting helpers."""

import os
import sys


def supports_color(stream=None):
    stream = stream or sys.stdout
    if os.environ.get("NO_COLOR"):
        return False
    term = os.environ.get("TERM", "")
    return hasattr(stream, "isatty") and stream.isatty() and term.lower() != "dumb"


class Palette:
    def __init__(self, enabled):
        self.enabled = enabled

    def bold(self, text):
        return self._wrap(text, "1")

    def green(self, text):
        return self._wrap(text, "32")

    def dim(self, text):
        return self._wrap(text, "2")

    def cyan(self, text):
        return self._wrap(text, "36")

    def _wrap(self, text, code):
        if not self.enabled:
            return text
        return "\033[%sm%s\033[0m" % (code, text)


def fmt_money(value, currency="$"):
    return "%s%s" % (currency, format(float(value), ",.2f"))


def fmt_number(value, digits=2):
    text = ("%%.%df" % digits) % float(value)
    return text.rstrip("0").rstrip(".")


def format_breakdown(result, color=False):
    palette = Palette(color)
    currency = result.input.currency_symbol
    lines = [palette.bold("Print Cost Estimate")]
    lines.append(
        _line(
            "Filament",
            "%sg x %s/kg" % (
                fmt_number(result.input.grams),
                fmt_money(result.input.filament_price_per_kg, currency),
            ),
            fmt_money(result.filament_cost, currency),
        )
    )

    if result.input.include_electricity:
        lines.append(
            _line(
                "Electricity",
                "%sh x %sW x %s/kWh" % (
                    fmt_number(result.input.hours),
                    fmt_number(result.input.watts),
                    fmt_money(result.input.electricity_price_per_kwh, currency),
                ),
                fmt_money(result.electricity_cost, currency),
            )
        )
        if result.input.printer_name:
            lines.append(_info_line("Printer", result.input.printer_name))

    if result.machine_cost:
        lines.append(
            _line(
                "Machine wear",
                "%sh x %s/h" % (
                    fmt_number(result.input.hours),
                    fmt_money(result.input.machine_hourly, currency),
                ),
                fmt_money(result.machine_cost, currency),
            )
        )

    if result.labor_cost:
        lines.append(_line("Labor/setup", "flat", fmt_money(result.labor_cost, currency)))

    if result.failure_buffer:
        lines.append(
            _line(
                "Failure buffer",
                "%s%%" % fmt_number(result.input.failure_rate_percent),
                fmt_money(result.failure_buffer, currency),
            )
        )

    if result.tax_cost:
        lines.append(
            _line(
                "Tax",
                "%s%%" % fmt_number(result.input.tax_percent),
                fmt_money(result.tax_cost, currency),
            )
        )

    lines.append("-" * 48)
    lines.append(
        "%-30s %17s"
        % (palette.bold("Total cost"), palette.green(fmt_money(result.total_cost, currency)))
    )
    if result.suggested_price is not None:
        lines.append(
            "%-30s %17s"
            % (
                "Suggested price",
                palette.cyan(fmt_money(result.suggested_price, currency)),
            )
        )

    if result.warnings:
        lines.append("")
        for warning in result.warnings:
            lines.append(palette.dim("Note: %s" % warning))

    return "\n".join(lines)


def _line(label, detail, amount):
    return "%-15s %-22s %10s" % (label + ":", detail, amount)


def _info_line(label, detail):
    return "%-15s %s" % (label + ":", detail)
