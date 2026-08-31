"""Solar Yield Lab - Comprehensive Photovoltaic Energy Yield Calculator.

A dependency-free Python library for transparent preliminary photovoltaic
yield estimates with advanced features including monthly/daily calculations,
multiple panel types, ROI analysis, and flexible output formats.

Author: Solar Yield Lab Team
License: MIT
Version: 2.0.0
"""

from solar_yield_lib.core import (
    annual_energy,
    capacity_factor,
    monthly_energy,
    daily_energy,
    lifetime_energy,
    specific_yield,
)
from solar_yield_lib.panel import (
    PanelType,
    get_panel_specs,
    list_available_panels,
)
from solar_yield_lib.financial import (
    calculate_roi,
    calculate_lcoe,
    calculate_payback_period,
    FinancialResult,
)
from solar_yield_lib.exporter import (
    export_to_json,
    export_to_csv,
    YieldReport,
)
from solar_yield_lib.config import (
    Config,
    DEFAULT_CONFIG,
)

__version__ = "2.0.0"
__all__ = [
    # Core functions
    "annual_energy",
    "capacity_factor",
    "monthly_energy",
    "daily_energy",
    "lifetime_energy",
    "specific_yield",
    # Panel types
    "PanelType",
    "get_panel_specs",
    "list_available_panels",
    # Financial analysis
    "calculate_roi",
    "calculate_lcoe",
    "calculate_payback_period",
    "FinancialResult",
    # Export
    "export_to_json",
    "export_to_csv",
    "YieldReport",
    # Configuration
    "Config",
    "DEFAULT_CONFIG",
]
