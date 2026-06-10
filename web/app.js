const DEFAULTS = {
  grams: 82,
  filament: 20,
  time: "5h30m",
  kwh: 0.18,
  currency: "$",
  machineHourly: 0,
  labor: 0,
  failureRate: 0,
  markup: 0,
  tax: 0,
};

const state = {
  printers: [],
};

const fields = {};

document.addEventListener("DOMContentLoaded", async () => {
  cacheFields();
  bindEvents();
  await loadPrinters();
  renderPrinterMenus();
  updateManualWattsState();
  calculate();
});

function cacheFields() {
  for (const element of document.querySelectorAll("[id]")) {
    fields[toCamel(element.id)] = element;
  }
}

function bindEvents() {
  fields.estimateForm.addEventListener("input", calculate);
  fields.estimateForm.addEventListener("change", event => {
    if (event.target === fields.brand) {
      renderFamilyMenu();
      renderPrinterMenu();
    }
    if (event.target === fields.family) {
      renderPrinterMenu();
    }
    if (event.target === fields.includeElectricity) {
      fields.electricitySection.hidden = !fields.includeElectricity.checked;
    }
    if (event.target === fields.manualWattsEnabled) {
      updateManualWattsState();
    }
    calculate();
  });

  fields.reset.addEventListener("click", () => {
    fields.grams.value = DEFAULTS.grams;
    fields.filament.value = DEFAULTS.filament;
    fields.time.value = DEFAULTS.time;
    fields.kwh.value = DEFAULTS.kwh;
    fields.currency.value = DEFAULTS.currency;
    fields.includeElectricity.checked = true;
    fields.manualWattsEnabled.checked = false;
    fields.machineHourly.value = DEFAULTS.machineHourly;
    fields.labor.value = DEFAULTS.labor;
    fields.failureRate.value = DEFAULTS.failureRate;
    fields.markup.value = DEFAULTS.markup;
    fields.tax.value = DEFAULTS.tax;
    selectPrinter("Bambu Lab", "X series", "bambu-x1c");
    updateManualWattsState();
    calculate();
  });
}

async function loadPrinters() {
  try {
    const response = await fetch("printers.json", { cache: "no-store" });
    if (!response.ok) {
      throw new Error("Preset data did not load.");
    }
    state.printers = await response.json();
  } catch (error) {
    state.printers = fallbackPrinters();
    fields.status.textContent = "Using fallback presets";
  }
}

function renderPrinterMenus() {
  const brands = unique(state.printers.map(printer => printer.brand));
  fillSelect(fields.brand, brands.map(brand => [brand, brand]));
  selectValue(fields.brand, "Bambu Lab");
  renderFamilyMenu();
  selectValue(fields.family, "X series");
  renderPrinterMenu();
  selectValue(fields.printer, "bambu-x1c");
}

function renderFamilyMenu() {
  const brand = fields.brand.value;
  const families = unique(
    state.printers
      .filter(printer => printer.brand === brand)
      .map(printer => printer.family)
  );
  fillSelect(fields.family, families.map(family => [family, family]));
}

function renderPrinterMenu() {
  const brand = fields.brand.value;
  const family = fields.family.value;
  const printers = state.printers.filter(
    printer => printer.brand === brand && printer.family === family
  );
  fillSelect(
    fields.printer,
    printers.map(printer => [
      printer.id,
      `${printer.display_name} (${formatNumber(printer.estimated_average_watts)}W)`,
    ])
  );
}

function selectPrinter(brand, family, printerId) {
  selectValue(fields.brand, brand);
  renderFamilyMenu();
  selectValue(fields.family, family);
  renderPrinterMenu();
  selectValue(fields.printer, printerId);
}

function updateManualWattsState() {
  const enabled = fields.manualWattsEnabled.checked;
  fields.manualWattsField.hidden = !enabled;
  fields.brand.disabled = enabled;
  fields.family.disabled = enabled;
  fields.printer.disabled = enabled;
}

function calculate() {
  try {
    const input = readInput();
    const result = calculateCost(input);
    renderBreakdown(result);
    renderCommand(input);
    fields.status.textContent = "Ready";
  } catch (error) {
    fields.breakdown.innerHTML = `<div class="error">${escapeHtml(error.message)}</div>`;
    fields.command.textContent = "printcost";
    fields.status.textContent = "Check inputs";
  }
}

function readInput() {
  const includeElectricity = fields.includeElectricity.checked;
  const selectedPrinter = state.printers.find(printer => printer.id === fields.printer.value);
  const hours = includeElectricity ? parseTimeToHours(fields.time.value) : null;
  const watts = includeElectricity
    ? number(fields.manualWattsEnabled.checked ? fields.watts.value : selectedPrinter?.estimated_average_watts, "Watts")
    : null;

  return {
    grams: positiveNumber(fields.grams.value, "Filament used"),
    filamentPrice: number(fields.filament.value, "Filament price"),
    includeElectricity,
    hours,
    kwh: includeElectricity ? number(fields.kwh.value, "Electricity rate") : 0,
    watts: includeElectricity ? positiveNumber(watts, "Watts") : null,
    printer: fields.manualWattsEnabled.checked ? null : selectedPrinter,
    currency: fields.currency.value.trim() || "$",
    machineHourly: number(fields.machineHourly.value, "Machine wear"),
    labor: number(fields.labor.value, "Labor"),
    failureRate: number(fields.failureRate.value, "Failure buffer"),
    markup: number(fields.markup.value, "Markup"),
    tax: number(fields.tax.value, "Tax"),
  };
}

function calculateCost(input) {
  const filament = input.grams / 1000 * input.filamentPrice;
  const electricity = input.includeElectricity
    ? input.hours * input.watts / 1000 * input.kwh
    : 0;
  const machine = input.includeElectricity ? input.hours * input.machineHourly : 0;
  const subtotal = filament + electricity + machine + input.labor;
  const failure = subtotal * input.failureRate / 100;
  const taxable = subtotal + failure;
  const tax = taxable * input.tax / 100;
  const total = taxable + tax;
  const suggested = input.markup > 0 ? total * (1 + input.markup / 100) : null;

  return {
    input,
    filament,
    electricity,
    machine,
    subtotal,
    failure,
    tax,
    total,
    suggested,
  };
}

function renderBreakdown(result) {
  const { input } = result;
  const rows = [
    lineItem(
      "Filament",
      `${formatNumber(input.grams)}g x ${money(input.filamentPrice, input.currency)}/kg`,
      money(result.filament, input.currency)
    ),
  ];

  if (input.includeElectricity) {
    rows.push(
      lineItem(
        "Electricity",
        `${formatNumber(input.hours)}h x ${formatNumber(input.watts)}W x ${money(input.kwh, input.currency)}/kWh`,
        money(result.electricity, input.currency)
      )
    );
    rows.push(
      lineItem(
        "Printer",
        input.printer ? input.printer.display_name : "Manual watts",
        input.printer ? `${formatNumber(input.printer.estimated_average_watts)}W` : `${formatNumber(input.watts)}W`
      )
    );
  }

  if (result.machine > 0) {
    rows.push(lineItem("Machine wear", `${formatNumber(input.hours)}h`, money(result.machine, input.currency)));
  }

  if (input.labor > 0) {
    rows.push(lineItem("Labor/setup", "flat", money(input.labor, input.currency)));
  }

  if (result.failure > 0) {
    rows.push(lineItem("Failure buffer", `${formatNumber(input.failureRate)}%`, money(result.failure, input.currency)));
  }

  if (result.tax > 0) {
    rows.push(lineItem("Tax", `${formatNumber(input.tax)}%`, money(result.tax, input.currency)));
  }

  rows.push(`
    <div class="total-row">
      <span class="label">Total cost</span>
      <span class="amount">${money(result.total, input.currency)}</span>
    </div>
  `);

  if (result.suggested !== null) {
    rows.push(`
      <div class="suggested-row">
        <span>Suggested price</span>
        <span>${money(result.suggested, input.currency)}</span>
      </div>
    `);
  }

  fields.breakdown.innerHTML = rows.join("");
}

function renderCommand(input) {
  const parts = [
    "printcost",
    "--grams",
    formatArg(input.grams),
    "--filament",
    formatArg(input.filamentPrice),
  ];

  if (input.includeElectricity) {
    parts.push("--hours", quoteArg(fields.time.value.trim() || formatArg(input.hours)));
    if (input.printer) {
      parts.push("--printer", input.printer.id);
    } else {
      parts.push("--watts", formatArg(input.watts));
    }
    parts.push("--kwh", formatArg(input.kwh));
  } else {
    parts.push("--no-electricity");
  }

  if (input.machineHourly > 0) {
    parts.push("--machine-hourly", formatArg(input.machineHourly));
  }
  if (input.labor > 0) {
    parts.push("--labor", formatArg(input.labor));
  }
  if (input.failureRate > 0) {
    parts.push("--failure-rate", formatArg(input.failureRate));
  }
  if (input.markup > 0) {
    parts.push("--markup", formatArg(input.markup));
  }
  if (input.tax > 0) {
    parts.push("--tax", formatArg(input.tax));
  }

  fields.command.textContent = parts.join(" ");
}

function lineItem(label, detail, amount) {
  return `
    <div class="line-item">
      <span>
        <span class="label">${escapeHtml(label)}</span>
        <span class="detail">${escapeHtml(detail)}</span>
      </span>
      <span class="amount">${escapeHtml(amount)}</span>
    </div>
  `;
}

function parseTimeToHours(value) {
  const text = String(value || "").trim().toLowerCase();
  if (!text) {
    throw new Error("Print time is required when electricity is enabled.");
  }

  if (/^\d+(\.\d+)?$/.test(text)) {
    const hours = Number(text);
    if (hours > 0) {
      return hours;
    }
  }

  const colon = text.match(/^(\d+):([0-5]\d)(?::([0-5]\d))?$/);
  if (colon) {
    const hours = Number(colon[1]) + Number(colon[2]) / 60 + Number(colon[3] || 0) / 3600;
    if (hours > 0) {
      return hours;
    }
  }

  const duration = text.match(/^(?:(\d+(?:\.\d+)?)h)?\s*(?:(\d+(?:\.\d+)?)m)?$/);
  if (duration && (duration[1] || duration[2])) {
    const hours = Number(duration[1] || 0) + Number(duration[2] || 0) / 60;
    if (hours > 0) {
      return hours;
    }
  }

  throw new Error("Use time like 5.5, 5h30m, 330m, or 5:30.");
}

function number(value, label) {
  const parsed = Number(value);
  if (!Number.isFinite(parsed) || parsed < 0) {
    throw new Error(`${label} must be zero or greater.`);
  }
  return parsed;
}

function positiveNumber(value, label) {
  const parsed = Number(value);
  if (!Number.isFinite(parsed) || parsed <= 0) {
    throw new Error(`${label} must be greater than zero.`);
  }
  return parsed;
}

function fillSelect(select, options) {
  select.innerHTML = "";
  for (const [value, label] of options) {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = label;
    select.append(option);
  }
}

function selectValue(select, value) {
  if ([...select.options].some(option => option.value === value)) {
    select.value = value;
  }
}

function unique(values) {
  return [...new Set(values)];
}

function money(value, currency) {
  return `${currency}${Number(value).toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

function formatNumber(value) {
  return Number(value).toLocaleString(undefined, {
    maximumFractionDigits: 2,
  });
}

function formatArg(value) {
  return Number(value)
    .toFixed(3)
    .replace(/(\.\d*?)0+$/, "$1")
    .replace(/\.$/, "");
}

function quoteArg(value) {
  return /\s/.test(value) ? `"${value.replaceAll('"', '\\"')}"` : value;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function toCamel(value) {
  return value.replace(/-([a-z])/g, (_, letter) => letter.toUpperCase());
}

function fallbackPrinters() {
  return [
    {
      id: "bambu-x1c",
      brand: "Bambu Lab",
      family: "X series",
      display_name: "Bambu Lab X1 Carbon",
      estimated_average_watts: 110,
    },
    {
      id: "prusa-mk4s",
      brand: "Prusa",
      family: "MK series",
      display_name: "Original Prusa MK4S",
      estimated_average_watts: 100,
    },
  ];
}
