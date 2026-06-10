import unittest

from printcost.printers import (
    find_printer,
    load_printers,
    printer_brands,
    printer_families,
    printers_for,
)


class PrinterPresetTests(unittest.TestCase):
    def test_prusa_presets_are_available_by_alias(self):
        self.assertEqual(find_printer("mk4s").id, "prusa-mk4s")
        self.assertEqual(find_printer("core one").id, "prusa-core-one")
        self.assertEqual(find_printer("core one plus").id, "prusa-core-one-plus")
        self.assertEqual(find_printer("xl-5h").id, "prusa-xl-5-tool")
        self.assertEqual(find_printer("sl1").id, "prusa-sl1")

    def test_presets_have_brand_and_family(self):
        for printer in load_printers():
            self.assertTrue(printer.brand)
            self.assertTrue(printer.family)
            self.assertTrue(printer.sources)

    def test_menu_group_helpers(self):
        self.assertIn("Bambu Lab", printer_brands())
        self.assertIn("Prusa", printer_brands())
        self.assertIn("MK series", printer_families("Prusa"))
        self.assertGreaterEqual(len(printers_for("Prusa", "MK series")), 4)


if __name__ == "__main__":
    unittest.main()
