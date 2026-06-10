import unittest

from printcost.calculator import CostInput, calculate_cost


class CalculatorTests(unittest.TestCase):
    def test_filament_only(self):
        result = calculate_cost(CostInput(grams=82, filament_price_per_kg=20))
        self.assertAlmostEqual(result.filament_cost, 1.64)
        self.assertAlmostEqual(result.total_cost, 1.64)
        self.assertEqual(result.electricity_cost, 0)

    def test_electricity(self):
        result = calculate_cost(
            CostInput(
                grams=82,
                filament_price_per_kg=20,
                include_electricity=True,
                hours=5.5,
                watts=120,
                electricity_price_per_kwh=0.14,
            )
        )
        self.assertAlmostEqual(result.electricity_cost, 0.0924)
        self.assertAlmostEqual(result.total_cost, 1.7324)

    def test_optional_costs(self):
        result = calculate_cost(
            CostInput(
                grams=100,
                filament_price_per_kg=20,
                include_electricity=True,
                hours=2,
                watts=100,
                electricity_price_per_kwh=0.20,
                machine_hourly=1,
                labor_cost=3,
                failure_rate_percent=10,
                tax_percent=5,
                markup_percent=50,
            )
        )
        self.assertAlmostEqual(result.subtotal_before_buffers, 7.04)
        self.assertAlmostEqual(result.failure_buffer, 0.704)
        self.assertAlmostEqual(result.tax_cost, 0.3872)
        self.assertAlmostEqual(result.total_cost, 8.1312)
        self.assertAlmostEqual(result.suggested_price, 12.1968)

    def test_electricity_requires_time_and_watts(self):
        with self.assertRaises(ValueError):
            calculate_cost(CostInput(grams=82, include_electricity=True, watts=120))
        with self.assertRaises(ValueError):
            calculate_cost(CostInput(grams=82, include_electricity=True, hours=5.5))

    def test_rejects_negative_values(self):
        with self.assertRaises(ValueError):
            calculate_cost(CostInput(grams=-1))


if __name__ == "__main__":
    unittest.main()
