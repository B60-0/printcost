"""Command-line interface for Print Cost."""

import argparse
import json
import sys

from rich import box
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .calculator import CostInput, calculate_cost
from .config import (
    ConfigError,
    config_path,
    load_settings,
    save_settings,
    settings_for_display,
    update_setting,
)
from .formatting import fmt_money, fmt_number
from .printers import (
    find_printer,
    load_printers,
    printer_brands,
    printer_families,
    printers_for,
    require_printer,
)
from .tui import (
    make_console,
    print_choice_menu,
    print_result,
    print_step,
    print_wizard_header,
    prompt_bool,
    prompt_float,
    prompt_text,
    render_printers_table,
    render_result_panel,
    render_settings_table,
)
from .timeparse import TimeParseError, parse_time_to_hours


CONSOLE = make_console()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    parser = build_parser()

    if not argv:
        try:
            return run_interactive()
        except (KeyboardInterrupt, EOFError):
            print("\nCanceled.", file=sys.stderr)
            return 130

    args = parser.parse_args(argv)
    try:
        if args.command == "settings":
            return run_settings(args)
        if args.command == "printers":
            return run_printers(args)
        return run_calculation(args)
    except (ConfigError, TimeParseError, ValueError) as exc:
        return print_error(str(exc), as_json=getattr(args, "json", False))


def build_parser():
    parser = argparse.ArgumentParser(
        prog="printcost",
        description="Calculate the real cost of a 3D print.",
    )
    parser.add_argument("--grams", type=float, help="Filament used, in grams.")
    parser.add_argument(
        "--filament",
        "--filament-price",
        dest="filament_price",
        type=float,
        help="Filament price per kg.",
    )
    parser.add_argument(
        "--hours",
        "--time",
        dest="time_value",
        help="Print time, such as 5.5, 5h30m, 330m, or 5:30.",
    )
    parser.add_argument("--kwh", type=float, help="Electricity price per kWh.")
    parser.add_argument("--watts", type=float, help="Average printer watts while printing.")
    parser.add_argument("--printer", help="Printer preset id, such as bambu-x1c.")
    parser.add_argument(
        "--no-electricity",
        action="store_true",
        help="Skip electricity even if defaults include it.",
    )
    parser.add_argument("--failure-rate", type=float, help="Failure buffer percentage.")
    parser.add_argument("--markup", type=float, help="Suggested-price markup percentage.")
    parser.add_argument("--machine-hourly", type=float, help="Machine wear cost per hour.")
    parser.add_argument("--labor", type=float, help="Flat labor/setup cost.")
    parser.add_argument("--tax", type=float, help="Tax percentage.")
    parser.add_argument("--currency", help="Currency symbol for text output.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    parser.add_argument(
        "--advanced",
        action="store_true",
        help="Use advanced prompts when running the interactive calculator.",
    )
    parser.add_argument(
        "--save-defaults",
        action="store_true",
        help="Save provided values as future defaults.",
    )

    subparsers = parser.add_subparsers(dest="command")

    settings = subparsers.add_parser("settings", help="Show or update saved settings.")
    settings_sub = settings.add_subparsers(dest="settings_command")
    settings_sub.add_parser("show", help="Show saved settings.")
    settings_sub.add_parser("printer", help="Choose the saved printer from a menu.")
    settings_set = settings_sub.add_parser("set", help="Set a saved setting.")
    settings_set.add_argument("key")
    settings_set.add_argument("value")

    printers = subparsers.add_parser("printers", help="List or select printer presets.")
    printers_sub = printers.add_subparsers(dest="printers_command")
    printers_show = printers_sub.add_parser("show", help="Show printer presets.")
    printers_show.add_argument("printer_id", nargs="?")
    printers_set = printers_sub.add_parser("set", help="Save a default printer preset.")
    printers_set.add_argument("printer_id", nargs="?")

    return parser


def run_calculation(args):
    if args.grams is None:
        if args.advanced and not args.json:
            return run_interactive(advanced=True)
        return print_error("--grams is required for non-interactive calculations.", args.json)

    settings = load_settings()
    result = build_result_from_args(args, settings)

    if args.save_defaults:
        save_defaults_from_args(args, settings, result.input.include_electricity)

    if args.json:
        payload = result.to_dict()
        payload["config_path"] = str(config_path())
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        CONSOLE.print(render_result_panel(result))
        if args.save_defaults:
            CONSOLE.print("Saved defaults to %s" % config_path(), style="muted")
    return 0


def build_result_from_args(args, settings):
    warnings = []
    filament_price = (
        args.filament_price
        if args.filament_price is not None
        else settings.filament_price_per_kg
    )
    hours = parse_time_to_hours(args.time_value) if args.time_value else None
    electricity_price = args.kwh if args.kwh is not None else settings.electricity_price_per_kwh

    requested_printer = args.printer or settings.selected_printer
    printer = require_printer(requested_printer) if requested_printer else None
    watts = _first_positive(
        args.watts,
        settings.manual_watts,
        printer.estimated_average_watts if printer else None,
    )

    electric_args_supplied = any(
        value is not None for value in (args.time_value, args.kwh, args.watts, args.printer)
    )
    include_electricity = False
    if args.no_electricity:
        include_electricity = False
    elif hours is not None and watts is not None:
        include_electricity = settings.include_electricity or electric_args_supplied

    if not include_electricity and not args.no_electricity:
        if settings.include_electricity and hours is None:
            warnings.append("Electricity is enabled in settings but skipped because no print time was provided.")
        elif (settings.include_electricity or electric_args_supplied) and watts is None:
            warnings.append("Electricity was skipped because no printer preset or watts were available.")
        elif electric_args_supplied and hours is None:
            warnings.append("Electricity was skipped because no print time was provided.")

    cost_input = CostInput(
        grams=args.grams,
        filament_price_per_kg=filament_price,
        include_electricity=include_electricity,
        hours=hours,
        electricity_price_per_kwh=electricity_price,
        watts=watts,
        printer_id=printer.id if printer and include_electricity else None,
        printer_name=printer.display_name if printer and include_electricity else None,
        machine_hourly=_value_or_default(args.machine_hourly, settings.machine_hourly),
        failure_rate_percent=_value_or_default(args.failure_rate, settings.failure_rate_percent),
        markup_percent=_value_or_default(args.markup, settings.markup_percent),
        labor_cost=_value_or_default(args.labor, settings.labor_cost),
        tax_percent=_value_or_default(args.tax, settings.tax_percent),
        currency_symbol=args.currency or settings.currency_symbol,
    )
    return calculate_cost(cost_input, warnings)


def save_defaults_from_args(args, settings, include_electricity):
    if args.filament_price is not None:
        settings.filament_price_per_kg = args.filament_price
    if args.kwh is not None:
        settings.electricity_price_per_kwh = args.kwh
    if args.printer is not None:
        printer = require_printer(args.printer)
        settings.selected_printer = printer.id
    if args.watts is not None:
        settings.manual_watts = args.watts
    if args.currency:
        settings.currency_symbol = args.currency
    if args.failure_rate is not None:
        settings.failure_rate_percent = args.failure_rate
    if args.markup is not None:
        settings.markup_percent = args.markup
    if args.machine_hourly is not None:
        settings.machine_hourly = args.machine_hourly
    if args.labor is not None:
        settings.labor_cost = args.labor
    if args.tax is not None:
        settings.tax_percent = args.tax
    if args.no_electricity:
        settings.include_electricity = False
    elif include_electricity:
        settings.include_electricity = True
    save_settings(settings)


def run_settings(args):
    settings = load_settings()
    if args.settings_command in (None, "show"):
        print_settings(settings)
        return 0

    if args.settings_command == "printer":
        choice = choose_printer_menu(settings, allow_manual=True, allow_clear=True)
        if not choice:
            print("No changes.")
            return 0
        apply_printer_choice(settings, choice)
        save_settings(settings)
        print_printer_choice_saved(choice)
        print("Config: %s" % config_path())
        return 0

    if args.settings_command == "set":
        if args.key.strip().lower() == "printer" and args.value.strip().lower() in ("menu", "choose", "select"):
            choice = choose_printer_menu(settings, allow_manual=True, allow_clear=True)
            if not choice:
                print("No changes.")
                return 0
            apply_printer_choice(settings, choice)
            save_settings(settings)
            print_printer_choice_saved(choice)
            print("Config: %s" % config_path())
            return 0

        canonical, value = update_setting(settings, args.key, args.value)
        if canonical == "selected_printer" and value:
            printer = require_printer(value)
            settings.selected_printer = printer.id
            value = printer.id
        save_settings(settings)
        print("Saved %s = %s" % (canonical, value))
        print("Config: %s" % config_path())
        return 0

    raise ConfigError("Unknown settings command.")


def print_settings(settings):
    rows = []
    display = settings_for_display(settings)
    for key, value in display.items():
        if key == "filament":
            value = fmt_money(value, settings.currency_symbol) + "/kg"
        elif key == "kwh":
            value = fmt_money(value, settings.currency_symbol) + "/kWh"
        elif key == "printer":
            printer = find_printer(settings.selected_printer)
            if printer:
                value = "%s (%s)" % (printer.id, printer.display_name)
        elif key in ("failure_rate", "markup", "tax"):
            value = "%s%%" % fmt_number(value)
        elif key in ("machine_hourly", "labor") and isinstance(value, float):
            value = fmt_money(value, settings.currency_symbol)
        elif key == "watts" and isinstance(value, float):
            value = "%sW" % fmt_number(value)
        rows.append((key, value))
    CONSOLE.print(render_settings_table(settings, config_path(), rows))


def run_printers(args):
    settings = load_settings()
    if args.printers_command in (None, "show"):
        printer_id = getattr(args, "printer_id", None)
        if printer_id:
            print_printer(require_printer(printer_id))
        else:
            print_printers(settings.selected_printer)
        return 0

    if args.printers_command == "set":
        if not args.printer_id:
            choice = choose_printer_menu(settings, allow_manual=False, allow_clear=False)
            if not choice:
                print("No changes.")
                return 0
            printer = choice["printer"]
        else:
            printer = require_printer(args.printer_id)
        settings.selected_printer = printer.id
        settings.manual_watts = 0.0
        save_settings(settings)
        print("Saved default printer: %s (%sW estimate)" % (printer.id, fmt_number(printer.estimated_average_watts)))
        print("Config: %s" % config_path())
        return 0

    raise ValueError("Unknown printers command.")


def print_printers(selected_id=""):
    CONSOLE.print(render_printers_table(load_printers(), selected_id))
    CONSOLE.print("Use 'printcost printers show <id>' for notes and sources.", style="muted")


def print_printer(printer):
    table = Table.grid(expand=True)
    table.add_column(width=24, style="muted")
    table.add_column(ratio=1)
    table.add_row("ID", printer.id)
    table.add_row("Brand", printer.brand)
    table.add_row("Family", printer.family)
    table.add_row("Estimated watts", "%sW" % fmt_number(printer.estimated_average_watts))
    table.add_row("Confidence", printer.confidence)
    table.add_row("Notes", printer.notes)
    sources = "\n".join(printer.sources)
    table.add_row("Sources", sources)
    CONSOLE.print(
        Panel(
            table,
            title=Text(printer.display_name, style="brand"),
            border_style="panel.border",
            box=box.ROUNDED,
            padding=(1, 2),
        )
    )


def run_interactive(advanced=False):
    settings = load_settings()
    print_wizard_header(CONSOLE, advanced)

    print_step(CONSOLE, 1, 5, "Print material", "Start with the amount of filament used.")
    grams = ask_float("Filament used in grams", required=True, minimum=0.0, strict=True)

    print_step(CONSOLE, 2, 5, "Filament price", "Use the saved price or enter the spool price per kg.")
    filament_price = ask_float(
        "Filament price per kg",
        default=settings.filament_price_per_kg,
        minimum=0.0,
    )

    print_step(CONSOLE, 3, 5, "Electricity", "Skip this for a fast filament-only estimate.")
    include_electricity = ask_bool(
        "Include electricity cost",
        default=settings.include_electricity,
    )

    hours = None
    watts = None
    printer = None
    electricity_price = settings.electricity_price_per_kwh
    if include_electricity:
        print_step(CONSOLE, 4, 5, "Runtime and wattage", "Choose a preset or enter measured watts.")
        hours = ask_time("Print time")
        watts, printer = ask_printer_or_watts(settings)
        electricity_price = ask_float(
            "Electricity price per kWh",
            default=settings.electricity_price_per_kwh,
            minimum=0.0,
        )

    if not include_electricity:
        print_step(CONSOLE, 4, 5, "Runtime and wattage", "Skipped for this estimate.")

    extras = {
        "machine_hourly": settings.machine_hourly,
        "failure_rate_percent": settings.failure_rate_percent,
        "markup_percent": settings.markup_percent,
        "labor_cost": settings.labor_cost,
        "tax_percent": settings.tax_percent,
    }
    if advanced:
        if hours is not None:
            extras["machine_hourly"] = ask_float("Machine wear cost per hour", default=extras["machine_hourly"], minimum=0.0)
        extras["failure_rate_percent"] = ask_float("Failure buffer percentage", default=extras["failure_rate_percent"], minimum=0.0)
        extras["labor_cost"] = ask_float("Labor/setup cost", default=extras["labor_cost"], minimum=0.0)
        extras["tax_percent"] = ask_float("Tax percentage", default=extras["tax_percent"], minimum=0.0)
        extras["markup_percent"] = ask_float("Markup percentage", default=extras["markup_percent"], minimum=0.0)

    print_step(CONSOLE, 5, 5, "Estimate", "Here is the final breakdown.")
    result = calculate_cost(
        CostInput(
            grams=grams,
            filament_price_per_kg=filament_price,
            include_electricity=include_electricity,
            hours=hours,
            watts=watts,
            electricity_price_per_kwh=electricity_price,
            printer_id=printer.id if printer else None,
            printer_name=printer.display_name if printer else None,
            currency_symbol=settings.currency_symbol,
            **extras
        )
    )
    print_result(CONSOLE, result)
    return 0


def ask_float(prompt, default=None, required=False, minimum=None, strict=False):
    return prompt_float(
        CONSOLE,
        prompt,
        default=default,
        required=required,
        minimum=minimum,
        strict=strict,
    )


def ask_bool(prompt, default=False):
    return prompt_bool(CONSOLE, prompt, default=default)


def ask_time(prompt):
    while True:
        raw = prompt_text(CONSOLE, "%s (5.5, 5h30m, 330m, 5:30)" % prompt)
        try:
            return parse_time_to_hours(raw)
        except TimeParseError as exc:
            CONSOLE.print(str(exc), style="error")


def ask_printer_or_watts(settings):
    default_printer = find_printer(settings.selected_printer)
    default_watts = settings.manual_watts if settings.manual_watts > 0 else None

    while True:
        options = []
        if default_printer:
            options.append(
                {
                    "label": "Use saved printer: %s (%sW)" % (
                        default_printer.display_name,
                        fmt_number(default_printer.estimated_average_watts),
                    ),
                    "value": "default",
                }
            )
        if default_watts:
            options.append(
                {
                    "label": "Use saved manual watts: %sW" % fmt_number(default_watts),
                    "value": "default",
                }
            )

        options.extend(
            [
                {"label": "Choose printer preset", "value": "preset"},
                {"label": "Enter manual watts", "value": "manual"},
            ]
        )

        default_value = "default" if default_printer or default_watts else "preset"
        choice = ask_choice("Printer wattage", options, default_value=default_value)
        if not choice:
            continue

        if choice == "default" and default_printer:
            return default_printer.estimated_average_watts, default_printer
        if choice == "default" and default_watts:
            return default_watts, None

        if choice == "preset":
            preset_choice = choose_printer_menu(settings, allow_manual=False, allow_clear=False)
            if not preset_choice:
                continue
            printer = preset_choice["printer"]
            return printer.estimated_average_watts, printer

        if choice == "manual":
            watts = ask_float("Manual average watts", required=True, minimum=0.0, strict=True)
            return watts, None


def choose_printer_menu(settings, allow_manual=False, allow_clear=False):
    selected = find_printer(settings.selected_printer) if settings else None
    CONSOLE.print()
    CONSOLE.print("Choose a printer preset. This is optional and only affects electricity estimates.", style="muted")

    brand_options = [{"label": brand, "value": brand} for brand in printer_brands()]
    if allow_manual:
        brand_options.append({"label": "Manual watts", "value": "__manual__"})
    if allow_clear:
        brand_options.append({"label": "Clear saved printer", "value": "__clear__"})

    default_brand = selected.brand if selected else None
    brand = ask_choice("Printer brand", brand_options, default_value=default_brand)
    if not brand:
        return None
    if brand == "__clear__":
        return {"kind": "clear"}
    if brand == "__manual__":
        watts = ask_float("Manual average watts", required=True, minimum=0.0, strict=True)
        return {"kind": "manual", "watts": watts}

    families = printer_families(brand)
    family_options = [{"label": family, "value": family} for family in families]
    default_family = selected.family if selected and selected.brand == brand else None
    family = ask_choice("Rough model", family_options, default_value=default_family)
    if not family:
        return None

    models = printers_for(brand, family)
    if len(models) == 1:
        printer = models[0]
        CONSOLE.print("Selected %s." % printer.display_name, style="accent")
        return {"kind": "printer", "printer": printer}

    model_options = [
        {
            "label": "%s (%sW, %s)" % (
                printer.display_name,
                fmt_number(printer.estimated_average_watts),
                printer.confidence,
            ),
            "value": printer,
        }
        for printer in models
    ]
    default_model = selected if selected in models else None
    printer = ask_choice("Exact model", model_options, default_value=default_model)
    if not printer:
        return None
    return {"kind": "printer", "printer": printer}


def ask_choice(prompt, options, default_value=None):
    if not options:
        return None

    default_index = None
    for index, option in enumerate(options, start=1):
        if option["value"] == default_value:
            default_index = index
            break

    CONSOLE.print()
    print_choice_menu(CONSOLE, prompt, options, default_index)

    while True:
        raw = prompt_text(
            CONSOLE,
            "Select",
            default=str(default_index) if default_index else None,
        ).lower()
        if not raw and default_index:
            return options[default_index - 1]["value"]
        if raw in ("q", "quit", "c", "cancel"):
            return None
        try:
            selected = int(raw)
        except ValueError:
            CONSOLE.print("Enter a number, or 'q' to cancel.", style="error")
            continue
        if 1 <= selected <= len(options):
            return options[selected - 1]["value"]
        CONSOLE.print("Choose a number from 1 to %d." % len(options), style="error")


def apply_printer_choice(settings, choice):
    if choice["kind"] == "clear":
        settings.selected_printer = ""
        settings.manual_watts = 0.0
        return
    if choice["kind"] == "manual":
        settings.selected_printer = ""
        settings.manual_watts = choice["watts"]
        return
    printer = choice["printer"]
    settings.selected_printer = printer.id
    settings.manual_watts = 0.0


def print_printer_choice_saved(choice):
    if choice["kind"] == "clear":
        print("Cleared saved printer.")
    elif choice["kind"] == "manual":
        print("Saved manual watts: %sW" % fmt_number(choice["watts"]))
    else:
        printer = choice["printer"]
        print("Saved default printer: %s (%sW estimate)" % (printer.id, fmt_number(printer.estimated_average_watts)))


def _first_positive(*values):
    for value in values:
        if value is not None and value > 0:
            return value
    return None


def _value_or_default(value, default):
    return value if value is not None else default


def print_error(message, as_json=False):
    if as_json:
        print(json.dumps({"error": message}, sort_keys=True))
    else:
        print("Error: %s" % message, file=sys.stderr)
    return 2
