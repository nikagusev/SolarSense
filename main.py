from drafter import *
from dataclasses import dataclass
from bakery import assert_equal


@dataclass
class SolarSystem:
    """A named solar configuration and its household's daily demand."""
    name: str
    area: float
    sunlight_hours: float
    efficiency: float
    losses: float
    daily_usage: float


@dataclass
class State:
    """Information remembered while the visitor uses SolarSense."""
    current_system: SolarSystem
    generated_energy: float
    coverage_percentage: float
    saved_systems: list[SolarSystem]
    message: str
    calculated: bool


def initial_state() -> State:
    """Create a new session with example inputs and no saved systems."""
    return State(SolarSystem("My rooftop", 20.0, 5.0, 20.0, 15.0, 30.0),
                 0.0, 0.0, [], "", False)


def solar_energy(system: SolarSystem) -> float:
    """Estimate daily electricity in kWh at reference irradiance of 1 kW/m²."""
    return (system.area * system.sunlight_hours * system.efficiency / 100
            * (1 - system.losses / 100))


def coverage(energy: float, demand: float) -> float:
    """Return potential demand coverage, capped at 100 percent."""
    if demand <= 0:
        return 0.0
    return min(100.0, energy / demand * 100)


def remaining_energy(energy: float, demand: float) -> float:
    """Return the nonnegative daily energy shortfall in kWh."""
    if energy >= demand:
        return 0.0
    return demand - energy


def surplus_energy(energy: float, demand: float) -> float:
    """Return daily generation beyond daily household demand."""
    if energy <= demand:
        return 0.0
    return energy - demand


def validate(system: SolarSystem) -> str:
    """Return an explanation of the first invalid input, or an empty string."""
    if not system.name.strip():
        return "Please enter a system name."
    if not 0 < system.area <= 1000000:
        return "Panel area must be greater than zero and at most 1,000,000 m²."
    if not 0 <= system.sunlight_hours <= 24:
        return "Peak sunlight hours must be between 0 and 24."
    if not 0 < system.efficiency <= 100:
        return "Efficiency must be greater than 0 and at most 100%."
    if not 0 <= system.losses <= 100:
        return "System losses must be between 0 and 100%."
    if not 0 < system.daily_usage <= 1000000:
        return "Daily usage must be greater than zero and at most 1,000,000 kWh."
    return ""


def assessment(energy: float, demand: float) -> str:
    """Explain how estimated generation compares with household demand."""
    if round(energy - demand, 8) == 0:
        return "Your estimated solar generation matches your daily electricity needs."
    if energy > demand:
        return "Your estimated solar generation exceeds your daily electricity needs."
    return "Your solar panels could cover part of your daily electricity needs."


def navigation() -> list:
    """Create navigation links shared by the five pages."""
    return [Link("Home", "index"), " | ", Link("Calculator", "calculator"),
            " | ", Link("My Systems", "saved_systems"), " | ", Link("Learn", "learn"),
            HorizontalRule()]


@route
def index(state: State) -> Page:
    """Introduce SolarSense and link to its main features."""
    return Page(state, navigation() + [
        Header("SolarSense"),
        Header("Could solar power cover your household’s electricity needs?", 2),
        "Discover how solar energy could reduce your household's reliance on the grid.",
        Paragraph("Considering solar panels for your home? Compare different panel sizes and sunlight conditions before deciding what might work for you."),
        Header("Start here", 2),
        Paragraph("1. Read the Learn page to understand the inputs and equations."),
        Button("Start learning", "learn"),
        Paragraph("2. Try the calculator with sample values, then enter your own."),
        Button("Open calculator", "calculator"),
        Paragraph("3. Save and compare your results in My Systems."),
        Button("Explore saved systems", "saved_systems")
    ])


@route
def calculator(state: State) -> Page:
    """Display the input form, with the current configuration as defaults."""
    system = state.current_system
    content = navigation() + [Header("Solar Calculator")]
    if state.message != "":
        content.append(Paragraph(state.message))
    content += [
        Paragraph("Enter your system details, or load the sample to see how the calculator works."),
        Button("Load sample values", "load_sample"),
        "System name (a label for your saved calculation, e.g. My rooftop)", TextBox("name", system.name), LineBreak(),
        "Total solar panel area (m²): combined surface area of all panels", TextBox("area", str(system.area)), LineBreak(),
        "Average peak sunlight hours per day: equivalent hours of full-strength sunlight", TextBox("hours", str(system.sunlight_hours)),
        LineBreak(), "Solar panel efficiency (%): sunlight converted into electricity", TextBox("efficiency", str(system.efficiency)),
        LineBreak(), "Estimated system losses (%): energy lost through wiring, heat and equipment", TextBox("losses", str(system.losses)),
        LineBreak(), "Daily household electricity use (kWh): average daily energy use from your bill",
        TextBox("usage", str(system.daily_usage)), LineBreak(),
        Paragraph("Use peak sun hours, not total daylight hours. See Learn for an explanation."),
        Button("Calculate", "calculate")
    ]
    return Page(state, content)


@route
def load_sample(state: State) -> Page:
    """Restore sample inputs without deleting saved calculations."""
    state.current_system = initial_state().current_system
    state.generated_energy = 0.0
    state.coverage_percentage = 0.0
    state.calculated = False
    state.message = "Sample loaded. Select Calculate to see the example results."
    return calculator(state)


@route
def calculate(state: State, name: str, area: str, hours: str,
              efficiency: str, losses: str, usage: str) -> Page:
    """Validate the form, update state, and show the estimated results."""
    # try/except handles invalid numeric text without crashing the website.
    # float() converts a text input into a decimal number; ValueError means
    # that the text was not a valid number.
    try:
        system = SolarSystem(name.strip(), float(area), float(hours),
                             float(efficiency), float(losses), float(usage))
    except ValueError:
        state.message = "Please enter numbers in all five numerical fields."
        return calculator(state)
    error = validate(system)
    if error != "":
        state.message = error
        return calculator(state)
    state.current_system = system
    state.generated_energy = solar_energy(system)
    state.coverage_percentage = coverage(state.generated_energy, system.daily_usage)
    state.calculated = True
    state.message = ""
    return results(state)


@route
def results(state: State) -> Page:
    """Display the latest valid calculation and a button to save it."""
    if not state.calculated:
        return Page(state, navigation() + [Header("Your Results"),
                    "Calculate a system first.", Button("Open calculator", "calculator")])
    system = state.current_system
    energy = state.generated_energy
    demand = system.daily_usage
    return Page(state, navigation() + [
        Header("Your Results"), Header(system.name, 2),
        Paragraph(f"Daily solar production: {energy:.2f} kWh"),
        Paragraph(f"Daily household demand: {demand:.2f} kWh"),
        Header(f"{state.coverage_percentage:.1f}% potential solar coverage", 2),
        ProgressBar(state.coverage_percentage, 100),
        Paragraph(f"Remaining daily energy need: {remaining_energy(energy, demand):.2f} kWh"),
        Paragraph(f"Excess daily solar generation: {surplus_energy(energy, demand):.2f} kWh"),
        Paragraph(assessment(energy, demand)),
        Paragraph(f"Potential share still needed from other sources: {100 - state.coverage_percentage:.1f}%"),
        Paragraph(f"Estimated monthly solar production (30 days): {energy * 30:.2f} kWh"),
        Paragraph(f"Estimated yearly solar production (365 days): {energy * 365:.2f} kWh, assuming the same daily average."),
        Paragraph("Try changing panel area or sunlight hours and saving another result to compare your options."),
        Paragraph("This compares daily energy totals. Actual grid imports depend on when "
                  "electricity is generated and used, and on storage or export arrangements."),
        Button("Save this system", "save_system"),
        Button("Change inputs", "calculator")
    ])


@route
def save_system(state: State) -> Page:
    """Save a copy of the current calculated solar configuration."""
    if not state.calculated:
        state.message = "Calculate a system before saving it."
        return saved_systems(state)
    system = state.current_system
    state.saved_systems.append(SolarSystem(system.name, system.area, system.sunlight_hours,
                                           system.efficiency, system.losses, system.daily_usage))
    state.message = "System saved."
    return saved_systems(state)


@route
def saved_systems(state: State) -> Page:
    """Display each saved system with comparable production and coverage."""
    content = navigation() + [Header("My Solar Systems"),
                              "Compare your saved configurations during this session."]
    if state.message != "":
        content.append(Paragraph(state.message))
    if len(state.saved_systems) == 0:
        content.append(Paragraph("No saved systems yet. Calculate and save one first."))
    position = 0
    for system in state.saved_systems:
        energy = solar_energy(system)
        percent = coverage(energy, system.daily_usage)
        content += [HorizontalRule(), Header(system.name, 2),
                    Paragraph(f"Area: {system.area} m² | Peak sun: {system.sunlight_hours} hours"),
                    Paragraph(f"Efficiency: {system.efficiency}% | Losses: {system.losses}%"),
                    Paragraph(f"Generation: {energy:.2f} kWh/day | Demand: {system.daily_usage:.2f} kWh/day"),
                    Paragraph(f"Potential coverage: {percent:.1f}%"), ProgressBar(percent, 100),
                    Paragraph(f"Remaining need: {remaining_energy(energy, system.daily_usage):.2f} kWh/day"),
                    Button("Rename this system", "rename_form", [("position", position)]),
                    Button("Delete this system", "delete_system", [("position", position)])]
        position += 1
    content += [HorizontalRule(), Button("Calculate another system", "calculator")]
    return Page(state, content)


@route
def rename_form(state: State, position: int) -> Page:
    """Open a form for renaming the selected saved system."""
    if not 0 <= position < len(state.saved_systems):
        state.message = "That system could not be found."
        return saved_systems(state)
    return Page(state, navigation() + [
        Header("Rename Saved System"),
        Paragraph("Change the label without changing any saved calculation values."),
        TextBox("new_name", state.saved_systems[position].name),
        Button("Save new name", "rename_system", [("position", position)]),
        Button("Cancel", "saved_systems")
    ])


@route
def rename_system(state: State, position: int, new_name: str) -> Page:
    """Rename a saved calculation without changing its other values."""
    if not 0 <= position < len(state.saved_systems):
        state.message = "That system could not be found."
    elif not new_name.strip():
        state.message = "Please enter a nonempty name. Your original system was kept."
    else:
        state.saved_systems[position].name = new_name.strip()
        state.message = "System renamed."
    return saved_systems(state)


@route
def delete_system(state: State, position: int) -> Page:
    """Delete the chosen saved system if its list position is valid."""
    if 0 <= position < len(state.saved_systems):
        state.saved_systems.pop(position)
        state.message = "System deleted."
    else:
        state.message = "That system could not be found."
    return saved_systems(state)


@route
def learn(state: State) -> Page:
    """Explain the inputs, equations and limitations of the calculator."""
    return Page(state, navigation() + [
        Header("Learn About Solar"),
        Paragraph("SolarSense estimates how much electricity a solar panel system could produce and compares that amount with household electricity use."),
        Header("When would I use this tool?", 2),
        Paragraph("For example, if you are considering rooftop solar, compare a smaller and larger panel area to see how much of your daily electricity demand each might cover."),
        Header("How do solar panels work?", 2),
        Paragraph("Photovoltaic panels convert sunlight into electricity. An inverter "
                  "converts their direct current into alternating current for household use."),
        Header("What are peak sunlight hours?", 2),
        Paragraph("Peak sunlight hours are equivalent hours of sunlight at 1 kW/m², "
                  "not the total hours between sunrise and sunset."),
        Header("What do the calculator inputs mean?", 2),
        Paragraph("System name: a nickname for a calculation so you can find it later."),
        Paragraph("Area: the total surface area of the solar panels in square meters."),
        Paragraph("Peak sunlight hours: equivalent hours of full-strength sunlight each day."),
        Paragraph("Efficiency: the percentage of sunlight energy converted into electricity."),
        Paragraph("Losses: the percentage of generated energy lost through heat, wiring and equipment."),
        Paragraph("Daily usage: the electricity your household uses each day in kilowatt-hours (kWh). Divide monthly usage on your electricity bill by the number of days in the billing period."),
        Header("How is energy calculated?", 2),
        Paragraph("Daily kWh = area × peak sun hours × 1 kW/m² × efficiency × (1 − losses). "
                  "Efficiency and losses are converted from percentages to decimals."),
        Paragraph("Generation means the estimated amount of electricity produced by the panels in a day, measured in kWh."),
        Paragraph("Potential coverage = generation ÷ daily usage × 100, capped at 100%."),
        Header("Worked example", 2),
        Paragraph("Suppose your home uses 30 kWh per day and you install 20 m² of panels receiving 5 peak sunlight hours, with 20% efficiency and 15% losses."),
        Paragraph("Daily generation = 20 × 5 × 1 × 0.20 × 0.85 = 17 kWh."),
        Paragraph("Potential coverage = 17 ÷ 30 × 100 = 56.7%. The remaining daily energy need is 30 − 17 = 13 kWh."),
        Paragraph("This means the panels could generate about 57% of your daily electricity demand. Actual grid use also depends on when you use the electricity."),
        Button("Load this example", "load_sample"),
        Header("Can I stop using the grid?", 2),
        Paragraph("Not necessarily. Solar panels do not generate electricity at night. "
                  "Daily energy totals cannot predict actual grid purchases or off-grid operation."),
        Paragraph("This is an educational estimate, not a professional installation forecast."),
        Button("Try the calculator", "calculator")
    ])


def run_tests() -> None:
    """Test calculation helpers, routes, and common input errors."""
    system = SolarSystem("Test", 20.0, 5.0, 20.0, 15.0, 30.0)
    assert_equal(solar_energy(system), 17.0)
    assert_equal(solar_energy(SolarSystem("Dark", 20, 0, 20, 15, 30)), 0.0)
    assert_equal(round(coverage(17, 30), 2), 56.67)
    assert_equal(coverage(40, 30), 100.0)
    assert_equal(coverage(20, 0), 0.0)
    assert_equal(remaining_energy(17, 30), 13.0)
    assert_equal(remaining_energy(40, 30), 0.0)
    assert_equal(surplus_energy(40, 30), 10.0)
    assert_equal(surplus_energy(17, 30), 0.0)
    assert_equal(validate(system), "")
    assert_equal(validate(SolarSystem("Test", -1, 5, 20, 15, 30)) != "", True)
    assert_equal(validate(SolarSystem("Test", 20, 5, 101, 15, 30)) != "", True)
    assert_equal(validate(SolarSystem("Test", 20, 5, 20, 15, 0)) != "", True)
    assert_equal(validate(SolarSystem("Test", 20, float("nan"), 20, 15, 30)) != "", True)
    assert_equal(assessment(30, 30), "Your estimated solar generation matches your daily electricity needs.")
    assert_equal(assessment(31, 30), "Your estimated solar generation exceeds your daily electricity needs.")
    assert_equal(index(initial_state()).state, initial_state())
    assert_equal(calculator(initial_state()).state, initial_state())
    assert_equal(results(initial_state()).state.calculated, False)
    assert_equal(learn(initial_state()).state, initial_state())
    assert_equal(saved_systems(initial_state()).state.saved_systems, [])
    calculated = calculate(initial_state(), "Test", "20", "5", "20", "15", "30").state
    assert_equal(calculated.current_system, system)
    assert_equal(calculated.generated_energy, 17.0)
    assert_equal(round(calculated.coverage_percentage, 2), 56.67)
    assert_equal(results(calculated).state.calculated, True)
    assert_equal(calculate(initial_state(), "Test", "bad", "5", "20", "15", "30").state.message,
                 "Please enter numbers in all five numerical fields.")
    assert_equal(calculate(initial_state(), "Test", "20", "5", "20", "15", "0").state.calculated, False)
    assert_equal(save_system(initial_state()).state.saved_systems, [])
    assert_equal(save_system(calculated).state.saved_systems, [system])
    updated = calculate(calculated, "Second", "40", "5", "20", "15", "30").state
    assert_equal(save_system(updated).state.saved_systems[0], system)
    assert_equal(len(saved_systems(updated).state.saved_systems), 2)
    assert_equal(delete_system(updated, 0).state.saved_systems[0].name, "Second")
    assert_equal(len(delete_system(updated, 99).state.saved_systems), 1)
    assert_equal(delete_system(updated, 0).state.saved_systems, [])
    saved = save_system(calculate(initial_state(), "Original", "20", "5", "20", "15", "30").state).state
    assert_equal(rename_form(saved, 0).state.saved_systems[0].name, "Original")
    renamed = rename_system(saved, 0, "  Rooftop  ").state
    assert_equal(renamed.saved_systems[0], SolarSystem("Rooftop", 20, 5, 20, 15, 30))
    assert_equal(solar_energy(renamed.saved_systems[0]), 17.0)
    assert_equal(renamed.current_system.name, "Original")
    assert_equal(rename_system(renamed, 0, " ").state.saved_systems[0].name, "Rooftop")
    assert_equal(rename_system(renamed, 99, "Other").state.saved_systems[0].name, "Rooftop")
    sample = load_sample(renamed).state
    assert_equal(sample.current_system, initial_state().current_system)
    assert_equal(sample.calculated, False)
    assert_equal(len(sample.saved_systems), 1)


set_site_information(
    author="Nika Gusev",
    description="Estimate solar electricity production and potential reductions in grid dependence.",
    sources="Drafter documentation, PVWatts, PVGIS, and ChatGPT.",
    planning=["PLANNING.md"],
    links=[
        "https://github.com/nikagusev/SolarSense",
        "https://pvwatts.nlr.gov/pvwatts.php",
        "https://drafter-edu.github.io/drafter/"
    ]
)

# CSS is optional presentation styling; it does not affect the Python calculations.
# Selectors choose HTML elements and the properties control their appearance.
add_website_css("body", "background-color: #f5faf7; color: #19382b; line-height: 1.65;")
add_website_css("h1", "color: #176447; font-weight: 700;")
add_website_css("h2", "color: #276749;")
add_website_css("button", "margin: 6px; padding: 10px 16px; border-radius: 10px; font-weight: 600;")
add_website_css("input", "margin: 6px 0 16px 0; padding: 9px; max-width: 100%; border: 1px solid #a5c9b5; border-radius: 8px;")
add_website_css("progress", "width: 100%; accent-color: #25865b;")
run_tests()
start_server(initial_state())


