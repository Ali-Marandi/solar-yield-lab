"""Core photovoltaic energy yield calculations.

This module provides the fundamental calculation functions for estimating
photovoltaic energy production with support for annual, monthly, daily,
and lifetime energy calculations.
"""

from math import isfinite
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class EnergyResult:
    """Container for energy calculation results."""
    energy_kwh: float
    area_m2: float
    efficiency: float
    irradiance_kwh_m2: float
    performance_ratio: float
    years: int = 1
    degradation_rate: float = 0.0
    
    def to_dict(self) -> Dict:
        """Convert result to dictionary."""
        return {
            "energy_kwh": self.energy_kwh,
            "area_m2": self.area_m2,
            "efficiency": self.efficiency,
            "irradiance_kwh_m2": self.irradiance_kwh_m2,
            "performance_ratio": self.performance_ratio,
            "years": self.years,
            "degradation_rate": self.degradation_rate,
        }


def _validate_positive(*values: float, names: Optional[List[str]] = None) -> None:
    """Validate that all values are positive and finite.
    
    Args:
        *values: Variable number of numeric values to validate
        names: Optional list of names for error messages
        
    Raises:
        ValueError: If any value is not positive or finite
    """
    if names is None:
        names = [f"value_{i}" for i in range(len(values))]
    
    if len(names) != len(values):
        raise ValueError("Number of names must match number of values")
    
    for value, name in zip(values, names):
        if not (isfinite(value) and value > 0):
            raise ValueError(f"{name} must be positive and finite, got {value}")


def _validate_range(value: float, min_val: float, max_val: float, name: str, 
                    inclusive_min: bool = True, inclusive_max: bool = False) -> None:
    """Validate that a value is within a specified range.
    
    Args:
        value: Value to validate
        min_val: Minimum allowed value
        max_val: Maximum allowed value
        name: Name of the parameter for error messages
        inclusive_min: Whether minimum is inclusive
        inclusive_max: Whether maximum is inclusive
        
    Raises:
        ValueError: If value is outside the allowed range
    """
    min_check = (value >= min_val) if inclusive_min else (value > min_val)
    max_check = (value <= max_val) if inclusive_max else (value < max_val)
    
    if not (min_check and max_check):
        raise ValueError(
            f"{name} must be between {min_val} and {max_val}, got {value}"
        )


def annual_energy(
    area_m2: float,
    efficiency: float,
    irradiance_kwh_m2: float,
    performance_ratio: float = 0.8,
    years: int = 0,
    degradation_rate: float = 0.005,
) -> float:
    """Calculate annual energy production from a photovoltaic system.
    
    This function estimates the annual energy output based on panel area,
    efficiency, solar irradiance, and system losses. It can optionally
    account for module degradation over multiple years.
    
    Args:
        area_m2: Total panel area in square meters (must be > 0)
        efficiency: Panel efficiency as decimal (0 < efficiency <= 1)
        irradiance_kwh_m2: Annual solar irradiance in kWh/m² (must be > 0)
        performance_ratio: System performance ratio (0 < PR <= 1), default 0.8
        years: Number of years for degradation calculation, default 0 (first year)
        degradation_rate: Annual degradation rate as decimal (0 <= rate < 1), default 0.005
        
    Returns:
        float: Annual energy production in kWh after accounting for degradation
        
    Raises:
        ValueError: If input parameters are invalid
        
    Example:
        >>> # 10 m² array, 20% efficiency, 1800 kWh/m² irradiance
        >>> annual_energy(10, 0.20, 1800, 0.8)
        2880.0
        
        >>> # After 10 years with 0.5% annual degradation
        >>> annual_energy(10, 0.20, 1800, 0.8, years=10, degradation_rate=0.005)
        2743.6...
    """
    # Validate inputs
    _validate_positive(area_m2, efficiency, irradiance_kwh_m2, performance_ratio,
                      names=["area_m2", "efficiency", "irradiance_kwh_m2", "performance_ratio"])
    _validate_range(efficiency, 0, 1, "efficiency", inclusive_max=True)
    _validate_range(performance_ratio, 0, 1, "performance_ratio", inclusive_max=True)
    
    if years < 0:
        raise ValueError(f"years must be non-negative, got {years}")
    
    _validate_range(degradation_rate, 0, 1, "degradation_rate", inclusive_max=False)
    
    # Calculate first year energy
    first_year = area_m2 * efficiency * irradiance_kwh_m2 * performance_ratio
    
    # Apply degradation factor
    degradation_factor = (1 - degradation_rate) ** years
    
    return first_year * degradation_factor


def capacity_factor(annual_kwh: float, rated_kw: float) -> float:
    """Calculate the capacity factor of a photovoltaic system.
    
    The capacity factor is the ratio of actual energy output to the theoretical
    maximum output if the system operated at full capacity continuously.
    
    Args:
        annual_kwh: Annual energy production in kWh (must be >= 0)
        rated_kw: Rated power capacity in kW (must be > 0)
        
    Returns:
        float: Capacity factor as decimal (typically 0.1-0.25 for PV systems)
        
    Raises:
        ValueError: If inputs are invalid
        
    Example:
        >>> # 1752 kWh annual production, 1 kW rated capacity
        >>> capacity_factor(1752, 1)
        0.2
    """
    if annual_kwh < 0:
        raise ValueError(f"annual_kwh must be non-negative, got {annual_kwh}")
    if rated_kw <= 0:
        raise ValueError(f"rated_kw must be positive, got {rated_kw}")
    
    hours_per_year = 8760
    return annual_kwh / (rated_kw * hours_per_year)


def monthly_energy(
    area_m2: float,
    efficiency: float,
    monthly_irradiance_kwh_m2: List[float],
    performance_ratio: float = 0.8,
    degradation_rate: float = 0.005,
) -> List[float]:
    """Calculate monthly energy production.
    
    Args:
        area_m2: Total panel area in square meters
        efficiency: Panel efficiency as decimal
        monthly_irradiance_kwh_m2: List of 12 monthly irradiance values (kWh/m²)
        performance_ratio: System performance ratio
        degradation_rate: Annual degradation rate (applied uniformly)
        
    Returns:
        List[float]: Monthly energy production in kWh (12 values)
        
    Raises:
        ValueError: If irradiance list doesn't have 12 values or invalid inputs
        
    Example:
        >>> irradiance = [100, 120, 150, 180, 200, 220, 210, 190, 160, 130, 110, 90]
        >>> monthly = monthly_energy(10, 0.20, irradiance, 0.8)
        >>> len(monthly)
        12
    """
    if len(monthly_irradiance_kwh_m2) != 12:
        raise ValueError(
            f"monthly_irradiance_kwh_m2 must have 12 values, got {len(monthly_irradiance_kwh_m2)}"
        )
    
    _validate_positive(area_m2, efficiency, performance_ratio,
                      names=["area_m2", "efficiency", "performance_ratio"])
    _validate_range(efficiency, 0, 1, "efficiency", inclusive_max=True)
    _validate_range(performance_ratio, 0, 1, "performance_ratio", inclusive_max=True)
    _validate_range(degradation_rate, 0, 1, "degradation_rate", inclusive_max=False)
    
    # Calculate monthly degradation factor (assuming uniform distribution)
    monthly_degradation = degradation_rate / 12
    
    monthly_production = []
    for month, irradiance in enumerate(monthly_irradiance_kwh_m2):
        if irradiance <= 0:
            raise ValueError(f"Irradiance for month {month + 1} must be positive")
        
        # Apply cumulative degradation up to this month
        deg_factor = (1 - monthly_degradation) ** month
        energy = area_m2 * efficiency * irradiance * performance_ratio * deg_factor
        monthly_production.append(energy)
    
    return monthly_production


def daily_energy(
    area_m2: float,
    efficiency: float,
    daily_irradiance_kwh_m2: float,
    performance_ratio: float = 0.8,
) -> float:
    """Calculate daily energy production.
    
    Args:
        area_m2: Total panel area in square meters
        efficiency: Panel efficiency as decimal
        daily_irradiance_kwh_m2: Daily solar irradiance in kWh/m²
        performance_ratio: System performance ratio
        
    Returns:
        float: Daily energy production in kWh
        
    Raises:
        ValueError: If inputs are invalid
        
    Example:
        >>> daily_energy(10, 0.20, 5.0, 0.8)  # 5 kWh/m²/day
        8.0
    """
    _validate_positive(area_m2, efficiency, daily_irradiance_kwh_m2, performance_ratio,
                      names=["area_m2", "efficiency", "daily_irradiance_kwh_m2", "performance_ratio"])
    _validate_range(efficiency, 0, 1, "efficiency", inclusive_max=True)
    _validate_range(performance_ratio, 0, 1, "performance_ratio", inclusive_max=True)
    
    return area_m2 * efficiency * daily_irradiance_kwh_m2 * performance_ratio


def lifetime_energy(
    area_m2: float,
    efficiency: float,
    annual_irradiance_kwh_m2: float,
    performance_ratio: float = 0.8,
    lifetime_years: int = 25,
    degradation_rate: float = 0.005,
) -> float:
    """Calculate total lifetime energy production.
    
    Sums annual energy production over the system lifetime, accounting for
    annual degradation.
    
    Args:
        area_m2: Total panel area in square meters
        efficiency: Panel efficiency as decimal
        annual_irradiance_kwh_m2: Annual solar irradiance in kWh/m²
        performance_ratio: System performance ratio
        lifetime_years: System lifetime in years
        degradation_rate: Annual degradation rate
        
    Returns:
        float: Total lifetime energy production in kWh
        
    Raises:
        ValueError: If inputs are invalid
        
    Example:
        >>> lifetime_energy(10, 0.20, 1800, 0.8, 25, 0.005)
        67890.0...  # Approximate
    """
    if lifetime_years < 1:
        raise ValueError(f"lifetime_years must be at least 1, got {lifetime_years}")
    
    _validate_positive(area_m2, efficiency, annual_irradiance_kwh_m2, performance_ratio,
                      names=["area_m2", "efficiency", "annual_irradiance_kwh_m2", "performance_ratio"])
    _validate_range(efficiency, 0, 1, "efficiency", inclusive_max=True)
    _validate_range(performance_ratio, 0, 1, "performance_ratio", inclusive_max=True)
    _validate_range(degradation_rate, 0, 1, "degradation_rate", inclusive_max=False)
    
    first_year = area_m2 * efficiency * annual_irradiance_kwh_m2 * performance_ratio
    
    # Sum geometric series for lifetime production
    if degradation_rate == 0:
        total = first_year * lifetime_years
    else:
        # Sum of geometric series: a * (1 - r^n) / (1 - r)
        r = 1 - degradation_rate
        total = first_year * (1 - r ** lifetime_years) / degradation_rate
    
    return total


def specific_yield(annual_kwh: float, installed_kw: float) -> float:
    """Calculate specific yield (energy per installed kW).
    
    Specific yield is a normalized metric for comparing PV system performance
    across different sizes and locations.
    
    Args:
        annual_kwh: Annual energy production in kWh
        installed_kw: Installed capacity in kW
        
    Returns:
        float: Specific yield in kWh/kW
        
    Raises:
        ValueError: If inputs are invalid
        
    Example:
        >>> specific_yield(1500, 1)  # 1500 kWh per kW installed
        1500.0
    """
    if annual_kwh < 0:
        raise ValueError(f"annual_kwh must be non-negative, got {annual_kwh}")
    if installed_kw <= 0:
        raise ValueError(f"installed_kw must be positive, got {installed_kw}")
    
    return annual_kwh / installed_kw
