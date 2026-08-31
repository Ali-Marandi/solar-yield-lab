# Solar Yield Lab

[![Tests](https://github.com/solar-yield-lab/solar-yield/actions/workflows/tests.yml/badge.svg)](https://github.com/solar-yield-lab/solar-yield/actions)
[![Python Versions](https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12%20|%203.13-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

## Comprehensive Photovoltaic Energy Yield Calculator

A dependency-free Python library for transparent preliminary photovoltaic yield estimates with advanced features including:

- ✅ Annual, monthly, daily, and lifetime energy calculations
- ✅ Multiple panel technology types with specifications database
- ✅ Financial analysis (ROI, LCOE, payback period, NPV, IRR)
- ✅ Temperature-adjusted efficiency calculations
- ✅ Configuration presets for different scenarios
- ✅ Location-specific data for major cities worldwide
- ✅ Export to JSON and CSV formats
- ✅ Comprehensive reporting capabilities
- ✅ Full backward compatibility with v1.0

## Quick Start

```python
from solar_yield_lib import annual_energy, capacity_factor

# Basic annual energy calculation
kwh = annual_energy(
    area_m2=10, 
    efficiency=0.20,
    irradiance_kwh_m2=1800, 
    performance_ratio=0.8
)
print(f"Annual production: {kwh:.0f} kWh")  # 2880 kWh

# Capacity factor
cf = capacity_factor(annual_kwh=kwh, rated_kw=2.0)
print(f"Capacity factor: {cf:.1%}")  # ~16.4%
```

## Advanced Features

### Panel Types Database

```python
from solar_yield_lib import get_panel_specs, list_available_panels, PanelTechnology

# Get predefined panel specifications
panel = get_panel_specs('mono_premium')
print(f"Efficiency: {panel.efficiency:.1%}")  # 23%
print(f"Cost: ${panel.cost_per_watt:.2f}/W")

# Filter panels by technology
mono_panels = list_available_panels(technology=PanelTechnology.MONOCRYSTALLINE)

# Create custom panel
from solar_yield_lib import create_custom_panel
custom = create_custom_panel(
    name="My Custom Panel",
    efficiency=0.21,
    cost_per_watt=0.55
)
```

### Financial Analysis

```python
from solar_yield_lib import calculate_roi

result = calculate_roi(
    total_investment=5000,
    annual_energy_kwh=7000,
    electricity_rate=0.12,
    lifetime_years=25
)

print(result.summary())
# Financial Analysis Summary:
#   Total Investment: $5,000.00
#   Lifetime Energy: 164,xxx kWh
#   LCOE: $0.0xx/kWh
#   ROI: xx.x%
#   Payback Period: x.x years
#   Net Present Value: $x,xxx.xx
#   Total Profit: $x,xxx.xx
```

### Monthly Energy Breakdown

```python
from solar_yield_lib import monthly_energy

irradiance = [100, 120, 150, 180, 200, 220, 210, 190, 160, 130, 110, 90]
monthly = monthly_energy(10, 0.20, irradiance, 0.8)

for month, energy in enumerate(monthly, 1):
    print(f"Month {month}: {energy:.0f} kWh")
```

### Comprehensive Reports

```python
from solar_yield_lib import create_yield_report, export_to_json

report = create_yield_report(
    location="Phoenix, AZ",
    system_capacity_kw=5.0,
    panel_area_m2=30,
    annual_energy_kwh=8500,
    monthly_energy_kwh=[700] * 12,
    lifetime_years=25,
    degradation_rate=0.005,
    capacity_factor=0.19
)

print(report.summary())
print(report.to_json())
```

### Configuration Presets

```python
from solar_yield_lib import get_config, Config

# Use predefined presets
conservative = get_config("conservative")
optimistic = get_config("optimistic")
commercial = get_config("commercial")

# Or create custom config
config = Config(
    performance_ratio=0.82,
    degradation_rate=0.004,
    discount_rate=0.05
)
```

### Location Data

```python
from solar_yield_lib import get_location, list_locations

# Get predefined location data
phoenix = get_location("phoenix_az")
print(f"Annual irradiance: {phoenix.annual_irradiance} kWh/m²")
print(f"Electricity rate: ${phoenix.electricity_rate}/kWh")

# Available locations: phoenix_az, berlin_de, sydney_au, tokyo_jp
```

## Installation

No installation required! Simply copy the `solar_yield_lib` package to your project:

```bash
# Clone or download the repository
git clone https://github.com/solar-yield-lab/solar-yield.git
cd solar-yield

# Or copy specific files as needed
cp -r solar_yield_lib/ your_project/
```

The library has **zero external dependencies** - it uses only Python standard library.

## API Reference

### Core Functions

| Function | Description |
|----------|-------------|
| `annual_energy()` | Calculate annual energy production |
| `monthly_energy()` | Calculate monthly energy breakdown |
| `daily_energy()` | Calculate daily energy production |
| `lifetime_energy()` | Calculate total lifetime production |
| `capacity_factor()` | Calculate system capacity factor |
| `specific_yield()` | Calculate kWh per installed kW |

### Panel Functions

| Function | Description |
|----------|-------------|
| `get_panel_specs()` | Get panel specifications by ID |
| `list_available_panels()` | List panels with optional filters |
| `create_custom_panel()` | Create custom panel specification |
| `compare_panels()` | Compare multiple panel types |

### Financial Functions

| Function | Description |
|----------|-------------|
| `calculate_roi()` | Comprehensive ROI analysis |
| `calculate_lcoe()` | Levelized cost of energy |
| `calculate_payback_period()` | Simple payback period |
| `compare_financial_scenarios()` | Compare multiple scenarios |

### Export Functions

| Function | Description |
|----------|-------------|
| `export_to_json()` | Export data to JSON format |
| `export_to_csv()` | Export data to CSV format |
| `create_yield_report()` | Create comprehensive report |
| `export_monthly_data()` | Export monthly energy data |

### Configuration Functions

| Function | Description |
|----------|-------------|
| `get_config()` | Get configuration preset |
| `list_config_presets()` | List available presets |
| `get_location()` | Get location data |
| `list_locations()` | List available locations |

## Configuration Presets

| Preset | Performance Ratio | Degradation | Lifetime | Use Case |
|--------|------------------|-------------|----------|----------|
| `default` | 0.80 | 0.5%/yr | 25 yrs | General purpose |
| `conservative` | 0.75 | 0.7%/yr | 20 yrs | Risk-averse estimates |
| `optimistic` | 0.85 | 0.3%/yr | 30 yrs | Best-case scenarios |
| `commercial` | 0.82 | 0.4%/yr | 25 yrs | Commercial installations |
| `residential` | 0.78 | 0.5%/yr | 25 yrs | Residential systems |
| `utility_scale` | 0.85 | 0.4%/yr | 30 yrs | Utility-scale plants |

## Available Locations

| Location ID | City | Climate | Annual Irradiance |
|-------------|------|---------|-------------------|
| `phoenix_az` | Phoenix, Arizona | Arid | 2200 kWh/m² |
| `berlin_de` | Berlin, Germany | Temperate | 1100 kWh/m² |
| `sydney_au` | Sydney, Australia | Temperate | 1600 kWh/m² |
| `tokyo_jp` | Tokyo, Japan | Temperate | 1400 kWh/m² |

## Panel Types Database

| Panel ID | Technology | Efficiency | Cost/W | Degradation |
|----------|------------|------------|--------|-------------|
| `mono_standard` | Monocrystalline | 20% | $0.50 | 0.5%/yr |
| `mono_premium` | Monocrystalline | 23% | $0.70 | 0.4%/yr |
| `poly_standard` | Polycrystalline | 17% | $0.40 | 0.6%/yr |
| `thin_film_cds` | Thin Film CdTe | 16% | $0.35 | 0.7%/yr |
| `perc_premium` | PERC | 22% | $0.60 | 0.45%/yr |
| `heterojunction` | HJT | 24% | $0.85 | 0.35%/yr |
| `bifacial_mono` | Bifacial Mono | 21% | $0.65 | 0.45%/yr |

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
python -m unittest -v

# Run specific test module
python -m unittest test_solar_yield_lib -v

# Run original tests (backward compatibility)
python -m unittest test_solar_yield -v
```

## Backward Compatibility

The library maintains full backward compatibility with v1.0 (`solar_yield.py`):

```python
# Original API still works
from solar_yield import annual_energy, capacity_factor

# New enhanced API available
from solar_yield_lib import monthly_energy, calculate_roi, get_panel_specs
```

## Project Structure

```
solar-yield/
├── solar_yield.py          # Original v1.0 module (backward compatible)
├── solar_yield_lib/        # New v2.0 package
│   ├── __init__.py         # Package exports
│   ├── core.py             # Core calculation functions
│   ├── panel.py            # Panel types database
│   ├── financial.py        # Financial analysis
│   ├── exporter.py         # Data export functions
│   └── config.py           # Configuration management
├── test_solar_yield.py     # Original tests
├── test_solar_yield_lib.py # Comprehensive v2.0 tests
├── examples/               # Example scripts
├── data/                   # Data files
└── reports/                # Generated reports
```

## Contributing

Contributions welcome! Areas for future development:

- [ ] Hourly simulation capabilities
- [ ] Shading analysis
- [ ] Battery storage integration
- [ ] More location data
- [ ] GUI interface
- [ ] Web API

## License

MIT License - see [LICENSE](LICENSE) for details.

## Disclaimer

This is a screening and education tool for preliminary estimates only. 
Not suitable for bankable PV simulations or financial investment decisions.
Consult qualified professionals for detailed project analysis.
