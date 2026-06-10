"""Render a static terminal preview of the Print Cost TUI."""

from pathlib import Path

from printcost.calculator import CostInput, calculate_cost
from printcost.tui import (
    make_console,
    print_choice_menu,
    print_step,
    print_wizard_header,
    render_result_panel,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "assets" / "printcost-tui.svg"


def main():
    console = make_console(record=True, width=88, force_terminal=True)
    console.clear()
    print_wizard_header(console, advanced=False)
    print_step(console, 1, 5, "Print material", "Start with the amount of filament used.")
    console.print("[label]Filament used in grams[/]: [accent]82[/]")
    print_step(console, 2, 5, "Filament price", "Use the saved price or enter the spool price per kg.")
    console.print("[label]Filament price per kg[/] [muted](20)[/]: [accent]20[/]")
    print_step(console, 3, 5, "Electricity", "Skip this for a fast filament-only estimate.")
    console.print("[label]Include electricity cost[/] [muted][y/n] (n)[/]: [accent]y[/]")
    print_step(console, 4, 5, "Runtime and wattage", "Choose a preset or enter measured watts.")
    console.print("[label]Print time (5.5, 5h30m, 330m, 5:30)[/]: [accent]5h30m[/]")
    print_choice_menu(
        console,
        "Printer wattage",
        [
            {"label": "Choose printer preset", "value": "preset"},
            {"label": "Enter manual watts", "value": "manual"},
        ],
        default_index=1,
    )
    print_choice_menu(
        console,
        "Printer brand",
        [
            {"label": "Bambu Lab", "value": "Bambu Lab"},
            {"label": "Prusa", "value": "Prusa"},
        ],
        default_index=2,
    )
    print_choice_menu(
        console,
        "Exact model",
        [
            {"label": "Original Prusa MK4S (100W, high)", "value": "prusa-mk4s"},
            {"label": "Original Prusa MK4 (100W, medium)", "value": "prusa-mk4"},
            {"label": "Original Prusa i3 MK3S+ (100W, medium)", "value": "prusa-mk3s-plus"},
        ],
        default_index=1,
    )
    console.print("[label]Electricity price per kWh[/] [muted](0.18)[/]: [accent]0.18[/]")
    print_step(console, 5, 5, "Estimate", "Here is the final breakdown.")
    result = calculate_cost(
        CostInput(
            grams=82,
            filament_price_per_kg=20,
            include_electricity=True,
            hours=5.5,
            watts=100,
            electricity_price_per_kwh=0.18,
            printer_id="prusa-mk4s",
            printer_name="Original Prusa MK4S",
        )
    )
    console.print(render_result_panel(result))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    console.save_svg(str(OUTPUT), title="Print Cost TUI")
    print("Wrote %s" % OUTPUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
