"""Rich terminal UI helpers for Print Cost."""

from rich import box
from rich.console import Console, Group
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table
from rich.text import Text
from rich.theme import Theme

from .formatting import fmt_money, fmt_number


THEME = Theme(
    {
        "brand": "bold #00a887",
        "accent": "#00a887",
        "accent.soft": "#7bd9c5",
        "muted": "#8a958f",
        "label": "bold #d6ded9",
        "money": "bold #7bd9c5",
        "warning": "#f6c177",
        "error": "bold #ff6b6b",
        "panel.border": "#2f6f5e",
        "panel.dim": "#26322f",
    }
)


def make_console(record=False, width=None, force_terminal=None, file=None):
    return Console(
        theme=THEME,
        record=record,
        width=width,
        force_terminal=force_terminal,
        color_system="truecolor",
        file=file,
    )


def print_wizard_header(console, advanced=False):
    subtitle = "Advanced wizard" if advanced else "Guided print-cost wizard"
    content = Group(
        Text("Print Cost", style="brand", justify="center"),
        Text(subtitle, style="muted", justify="center"),
    )
    console.print(
        Panel(
            content,
            border_style="panel.border",
            box=box.ROUNDED,
            padding=(1, 4),
        )
    )
    console.print(
        Text(
            "Enter accepts saved defaults. Electricity and printer wattage stay optional.",
            style="muted",
            justify="center",
        )
    )
    console.print()


def print_step(console, number, total, title, detail=""):
    done = "━" * number
    remaining = "─" * max(total - number, 0)
    progress = Text()
    progress.append(done, style="accent")
    progress.append(remaining, style="panel.dim")

    table = Table.grid(expand=True)
    table.add_column(ratio=1)
    table.add_column(justify="right", width=12)
    table.add_row(Text(title, style="label"), Text("Step %d/%d" % (number, total), style="muted"))
    if detail:
        table.add_row(Text(detail, style="muted"), progress)
    else:
        table.add_row(Text(""), progress)

    console.print(
        Panel(
            table,
            border_style="panel.border",
            box=box.ROUNDED,
            padding=(0, 2),
        )
    )


def prompt_float(console, label, default=None, required=False, minimum=None, strict=False):
    while True:
        raw = Prompt.ask(
            Text(label, style="label"),
            default=_default_text(default),
            show_default=default is not None,
            console=console,
        ).strip()
        if not raw and default is not None:
            return float(default)
        if not raw and not required:
            return 0.0
        try:
            value = float(raw)
        except ValueError:
            console.print("Please enter a number.", style="error")
            continue
        if minimum is not None:
            if strict and value <= minimum:
                console.print(
                    "Please enter a number greater than %s." % fmt_number(minimum),
                    style="error",
                )
                continue
            if not strict and value < minimum:
                console.print(
                    "Please enter a number at least %s." % fmt_number(minimum),
                    style="error",
                )
                continue
        return value


def prompt_bool(console, label, default=False):
    return Confirm.ask(Text(label, style="label"), default=default, console=console)


def prompt_text(console, label, default=None):
    return Prompt.ask(
        Text(label, style="label"),
        default=default,
        show_default=default is not None,
        console=console,
    ).strip()


def print_choice_menu(console, title, options, default_index=None):
    table = Table.grid(expand=True)
    table.add_column(width=8, justify="right")
    table.add_column(ratio=1)
    for index, option in enumerate(options, start=1):
        marker = "●" if index == default_index else " "
        number = Text("%s %d. " % (marker, index), style="accent" if index == default_index else "muted")
        label = Text(" " + option["label"], style="label" if index == default_index else "")
        table.add_row(number, label)

    console.print(
        Panel(
            table,
            title=Text(title, style="brand"),
            border_style="panel.border",
            box=box.ROUNDED,
            padding=(0, 2),
        )
    )


def render_result_panel(result):
    currency = result.input.currency_symbol
    table = Table.grid(expand=True)
    table.add_column(ratio=1)
    table.add_column(justify="right", width=14)

    table.add_row(
        _cost_label(
            "Filament",
            "%sg × %s/kg"
            % (
                fmt_number(result.input.grams),
                fmt_money(result.input.filament_price_per_kg, currency),
            ),
        ),
        Text(fmt_money(result.filament_cost, currency), style="money"),
    )

    if result.input.include_electricity:
        table.add_row(
            _cost_label(
                "Electricity",
                "%sh × %sW × %s/kWh"
                % (
                    fmt_number(result.input.hours),
                    fmt_number(result.input.watts),
                    fmt_money(result.input.electricity_price_per_kwh, currency),
                ),
            ),
            Text(fmt_money(result.electricity_cost, currency), style="money"),
        )
        if result.input.printer_name:
            table.add_row(_cost_label("Printer", result.input.printer_name), Text(""))

    if result.machine_cost:
        table.add_row(
            _cost_label(
                "Machine wear",
                "%sh × %s/h"
                % (
                    fmt_number(result.input.hours),
                    fmt_money(result.input.machine_hourly, currency),
                ),
            ),
            Text(fmt_money(result.machine_cost, currency), style="money"),
        )

    if result.labor_cost:
        table.add_row(_cost_label("Labor/setup", "flat"), Text(fmt_money(result.labor_cost, currency), style="money"))

    if result.failure_buffer:
        table.add_row(
            _cost_label("Failure buffer", "%s%%" % fmt_number(result.input.failure_rate_percent)),
            Text(fmt_money(result.failure_buffer, currency), style="money"),
        )

    if result.tax_cost:
        table.add_row(
            _cost_label("Tax", "%s%%" % fmt_number(result.input.tax_percent)),
            Text(fmt_money(result.tax_cost, currency), style="money"),
        )

    total = Table.grid(expand=True)
    total.add_column(ratio=1)
    total.add_column(justify="right", width=16)
    total.add_row(Text("Total cost", style="bold"), Text(fmt_money(result.total_cost, currency), style="money"))
    if result.suggested_price is not None:
        total.add_row(
            Text("Suggested price", style="accent"),
            Text(fmt_money(result.suggested_price, currency), style="money"),
        )

    group_items = [table, Text(""), total]
    if result.warnings:
        warning_text = Text()
        for warning in result.warnings:
            warning_text.append("Note: %s\n" % warning, style="warning")
        group_items.append(Text(""))
        group_items.append(warning_text)

    return Panel(
        Group(*group_items),
        title=Text("Print Cost Estimate", style="brand"),
        border_style="panel.border",
        box=box.ROUNDED,
        padding=(1, 2),
    )


def print_result(console, result):
    console.print()
    console.print(render_result_panel(result))


def render_settings_table(settings, config_location, display_items):
    table = Table(
        box=box.SIMPLE_HEAVY,
        border_style="panel.dim",
        show_header=True,
        header_style="label",
        expand=True,
    )
    table.add_column("Setting", style="muted")
    table.add_column("Value")
    for key, value in display_items:
        table.add_row(key, str(value))
    return Panel(
        Group(table, Text("Config: %s" % config_location, style="muted")),
        title=Text("Print Cost Settings", style="brand"),
        border_style="panel.border",
        box=box.ROUNDED,
        padding=(1, 2),
    )


def render_printers_table(printers, selected_id=""):
    table = Table(
        title="Printer Presets",
        title_style="brand",
        box=box.ROUNDED,
        border_style="panel.border",
        show_header=True,
        header_style="label",
    )
    table.add_column("", width=2)
    table.add_column("ID", no_wrap=True)
    table.add_column("Printer")
    table.add_column("Watts", justify="right")
    table.add_column("Confidence")
    current_group = None
    for printer in printers:
        group = "%s / %s" % (printer.brand, printer.family)
        if group != current_group:
            table.add_section()
            table.add_row("", Text(group, style="accent"), "", "", "")
            current_group = group
        table.add_row(
            "●" if printer.id == selected_id else "",
            printer.id,
            printer.display_name,
            fmt_number(printer.estimated_average_watts),
            printer.confidence,
        )
    return table


def _default_text(default):
    if default is None:
        return None
    return fmt_number(default)


def _cost_label(label, detail):
    text = Text()
    text.append(label, style="label")
    text.append("\n")
    text.append(detail, style="muted")
    return text
