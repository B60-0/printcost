import unittest
from io import StringIO

from printcost.calculator import CostInput, calculate_cost
from printcost.tui import make_console, print_choice_menu, render_result_panel


class TuiRenderTests(unittest.TestCase):
    def test_result_panel_contains_total_and_printer(self):
        console = make_console(record=True, width=80, force_terminal=False, file=StringIO())
        result = calculate_cost(
            CostInput(
                grams=82,
                filament_price_per_kg=20,
                include_electricity=True,
                hours=5.5,
                watts=100,
                electricity_price_per_kwh=0.18,
                printer_name="Original Prusa MK4S",
            )
        )
        console.print(render_result_panel(result))
        text = console.export_text(styles=False)
        self.assertIn("Print Cost Estimate", text)
        self.assertIn("Original Prusa MK4S", text)
        self.assertIn("$1.74", text)

    def test_choice_menu_has_readable_number_spacing(self):
        console = make_console(record=True, width=72, force_terminal=False, file=StringIO())
        print_choice_menu(
            console,
            "Printer wattage",
            [
                {"label": "Choose printer preset", "value": "preset"},
                {"label": "Enter manual watts", "value": "manual"},
            ],
            default_index=1,
        )
        text = console.export_text(styles=False)
        self.assertIn("1. Choose printer preset", text)
        self.assertIn("2. Enter manual watts", text)


if __name__ == "__main__":
    unittest.main()
