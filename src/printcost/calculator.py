"""Core cost calculation logic for Print Cost."""

from dataclasses import asdict, dataclass
from typing import List, Optional


DEFAULT_FILAMENT_PRICE = 20.0
DEFAULT_ELECTRICITY_PRICE = 0.18


@dataclass
class CostInput:
    grams: float
    filament_price_per_kg: float = DEFAULT_FILAMENT_PRICE
    include_electricity: bool = False
    hours: Optional[float] = None
    electricity_price_per_kwh: float = DEFAULT_ELECTRICITY_PRICE
    watts: Optional[float] = None
    printer_id: Optional[str] = None
    printer_name: Optional[str] = None
    machine_hourly: float = 0.0
    failure_rate_percent: float = 0.0
    markup_percent: float = 0.0
    labor_cost: float = 0.0
    tax_percent: float = 0.0
    currency_symbol: str = "$"


@dataclass
class CostResult:
    input: CostInput
    filament_cost: float
    electricity_cost: float
    machine_cost: float
    labor_cost: float
    failure_buffer: float
    tax_cost: float
    subtotal_before_buffers: float
    total_cost: float
    suggested_price: Optional[float]
    warnings: List[str]

    def to_dict(self):
        return {
            "inputs": asdict(self.input),
            "costs": {
                "filament": self.filament_cost,
                "electricity": self.electricity_cost,
                "machine_wear": self.machine_cost,
                "labor": self.labor_cost,
                "failure_buffer": self.failure_buffer,
                "tax": self.tax_cost,
                "subtotal_before_buffers": self.subtotal_before_buffers,
                "total": self.total_cost,
                "suggested_price": self.suggested_price,
            },
            "warnings": list(self.warnings),
        }


def calculate_cost(cost_input, warnings=None):
    """Calculate a print-cost estimate."""
    warnings = list(warnings or [])
    _validate_input(cost_input)

    filament_cost = (cost_input.grams / 1000.0) * cost_input.filament_price_per_kg

    electricity_cost = 0.0
    if cost_input.include_electricity:
        electricity_cost = (
            cost_input.hours
            * (cost_input.watts / 1000.0)
            * cost_input.electricity_price_per_kwh
        )

    machine_cost = 0.0
    if cost_input.machine_hourly and cost_input.hours:
        machine_cost = cost_input.machine_hourly * cost_input.hours

    labor_cost = cost_input.labor_cost
    subtotal = filament_cost + electricity_cost + machine_cost + labor_cost
    failure_buffer = subtotal * (cost_input.failure_rate_percent / 100.0)
    taxable_subtotal = subtotal + failure_buffer
    tax_cost = taxable_subtotal * (cost_input.tax_percent / 100.0)
    total = taxable_subtotal + tax_cost

    suggested_price = None
    if cost_input.markup_percent:
        suggested_price = total * (1.0 + cost_input.markup_percent / 100.0)

    return CostResult(
        input=cost_input,
        filament_cost=filament_cost,
        electricity_cost=electricity_cost,
        machine_cost=machine_cost,
        labor_cost=labor_cost,
        failure_buffer=failure_buffer,
        tax_cost=tax_cost,
        subtotal_before_buffers=subtotal,
        total_cost=total,
        suggested_price=suggested_price,
        warnings=warnings,
    )


def _validate_input(cost_input):
    _require_positive("grams", cost_input.grams)
    _require_non_negative("filament price", cost_input.filament_price_per_kg)
    _require_non_negative("electricity price", cost_input.electricity_price_per_kwh)
    _require_non_negative("machine hourly cost", cost_input.machine_hourly)
    _require_non_negative("failure rate", cost_input.failure_rate_percent)
    _require_non_negative("markup", cost_input.markup_percent)
    _require_non_negative("labor cost", cost_input.labor_cost)
    _require_non_negative("tax", cost_input.tax_percent)

    if cost_input.include_electricity:
        if cost_input.hours is None:
            raise ValueError("Electricity needs print time. Add --hours or --time.")
        if cost_input.watts is None:
            raise ValueError("Electricity needs printer wattage. Add --watts or --printer.")
        _require_positive("print time", cost_input.hours)
        _require_positive("printer watts", cost_input.watts)

    if cost_input.hours is not None:
        _require_positive("print time", cost_input.hours)
    if cost_input.watts is not None:
        _require_positive("printer watts", cost_input.watts)


def _require_positive(name, value):
    if value is None or value <= 0:
        raise ValueError("%s must be greater than zero." % name)


def _require_non_negative(name, value):
    if value is None or value < 0:
        raise ValueError("%s cannot be negative." % name)
