"""Financial analysis for photovoltaic systems.

This module provides functions for calculating return on investment (ROI),
levelized cost of energy (LCOE), payback period, and other financial metrics
for solar installations.
"""

from dataclasses import dataclass
from typing import List, Optional, Dict
from math import isfinite


@dataclass
class FinancialResult:
    """Container for financial analysis results.
    
    Attributes:
        total_investment: Initial investment cost in USD
        total_energy_lifetime: Total energy produced over lifetime in kWh
        lcoe: Levelized cost of energy in USD/kWh
        roi: Return on investment as decimal (e.g., 0.15 for 15%)
        payback_years: Years to recover initial investment
        net_present_value: NPV of the investment in USD
        internal_rate_return: IRR as decimal
        total_savings: Total savings over lifetime in USD
        profit: Net profit (savings - investment) in USD
    """
    total_investment: float
    total_energy_lifetime: float
    lcoe: float
    roi: float
    payback_years: float
    net_present_value: float
    internal_rate_return: float
    total_savings: float
    profit: float
    
    def to_dict(self) -> Dict:
        """Convert result to dictionary."""
        return {
            "total_investment_usd": self.total_investment,
            "total_energy_lifetime_kwh": self.total_energy_lifetime,
            "lcoe_usd_per_kwh": self.lcoe,
            "roi_decimal": self.roi,
            "roi_percent": self.roi * 100,
            "payback_years": self.payback_years,
            "net_present_value_usd": self.net_present_value,
            "internal_rate_return_decimal": self.internal_rate_return,
            "internal_rate_return_percent": self.internal_rate_return * 100,
            "total_savings_usd": self.total_savings,
            "profit_usd": self.profit,
        }
    
    def summary(self) -> str:
        """Generate human-readable summary."""
        return (
            f"Financial Analysis Summary:\n"
            f"  Total Investment: ${self.total_investment:,.2f}\n"
            f"  Lifetime Energy: {self.total_energy_lifetime:,.0f} kWh\n"
            f"  LCOE: ${self.lcoe:.3f}/kWh\n"
            f"  ROI: {self.roi * 100:.1f}%\n"
            f"  Payback Period: {self.payback_years:.1f} years\n"
            f"  Net Present Value: ${self.net_present_value:,.2f}\n"
            f"  Total Profit: ${self.profit:,.2f}"
        )


def calculate_roi(
    total_investment: float,
    annual_energy_kwh: float,
    electricity_rate: float,
    lifetime_years: int = 25,
    degradation_rate: float = 0.005,
    discount_rate: float = 0.05,
    annual_maintenance_cost: float = 0.0,
    inflation_rate: float = 0.02,
) -> FinancialResult:
    """Calculate comprehensive ROI for a photovoltaic system.
    
    Args:
        total_investment: Total installed cost in USD
        annual_energy_kwh: First year energy production in kWh
        electricity_rate: Cost of grid electricity in USD/kWh
        lifetime_years: System lifetime in years
        degradation_rate: Annual degradation rate
        discount_rate: Discount rate for NPV calculation
        annual_maintenance_cost: Annual maintenance/insurance cost in USD
        inflation_rate: Annual electricity price inflation rate
        
    Returns:
        FinancialResult: Comprehensive financial analysis
        
    Raises:
        ValueError: If inputs are invalid
        
    Example:
        >>> result = calculate_roi(
        ...     total_investment=5000,
        ...     annual_energy_kwh=7000,
        ...     electricity_rate=0.12
        ... )
        >>> result.roi > 0
        True
    """
    # Validate inputs
    if total_investment <= 0:
        raise ValueError(f"total_investment must be positive, got {total_investment}")
    if annual_energy_kwh <= 0:
        raise ValueError(f"annual_energy_kwh must be positive, got {annual_energy_kwh}")
    if electricity_rate <= 0:
        raise ValueError(f"electricity_rate must be positive, got {electricity_rate}")
    if lifetime_years < 1:
        raise ValueError(f"lifetime_years must be at least 1, got {lifetime_years}")
    if not 0 <= degradation_rate < 1:
        raise ValueError(f"degradation_rate must be between 0 and 1")
    if discount_rate < 0:
        raise ValueError(f"discount_rate must be non-negative")
    if annual_maintenance_cost < 0:
        raise ValueError(f"annual_maintenance_cost must be non-negative")
    
    # Calculate lifetime energy production
    total_energy = 0.0
    annual_savings = []
    discounted_savings = []
    
    for year in range(lifetime_years):
        # Energy with degradation
        energy_year = annual_energy_kwh * (1 - degradation_rate) ** year
        
        # Electricity rate with inflation
        rate_year = electricity_rate * (1 + inflation_rate) ** year
        
        # Annual savings
        savings = energy_year * rate_year - annual_maintenance_cost
        annual_savings.append(savings)
        
        # Discounted savings
        discounted = savings / ((1 + discount_rate) ** year)
        discounted_savings.append(discounted)
        
        total_energy += energy_year
    
    # Total savings over lifetime
    total_savings = sum(annual_savings)
    
    # Net Present Value
    npv = sum(discounted_savings) - total_investment
    
    # Calculate IRR using Newton-Raphson method
    irr = _calculate_irr([-total_investment] + discounted_savings, lifetime_years + 1)
    
    # Simple ROI (total returns / investment - 1)
    roi = (total_savings / total_investment) - 1
    
    # Payback period (when cumulative savings exceed investment)
    cumulative = 0.0
    payback_years = lifetime_years
    for year, savings in enumerate(annual_savings):
        cumulative += savings
        if cumulative >= total_investment:
            payback_years = year + 1
            break
    
    # Levelized Cost of Energy (LCOE)
    # LCOE = Total Costs / Total Energy
    total_costs = total_investment + sum(
        annual_maintenance_cost / ((1 + discount_rate) ** y) 
        for y in range(lifetime_years)
    )
    
    discounted_energy = sum(
        annual_energy_kwh * (1 - degradation_rate) ** y / ((1 + discount_rate) ** y)
        for y in range(lifetime_years)
    )
    
    lcoe = total_costs / discounted_energy if discounted_energy > 0 else float('inf')
    
    # Profit
    profit = total_savings - total_investment
    
    return FinancialResult(
        total_investment=total_investment,
        total_energy_lifetime=total_energy,
        lcoe=lcoe,
        roi=roi,
        payback_years=payback_years,
        net_present_value=npv,
        internal_rate_return=irr,
        total_savings=total_savings,
        profit=profit,
    )


def _calculate_irr(cash_flows: List[float], max_iterations: int = 100) -> float:
    """Calculate Internal Rate of Return using Newton-Raphson method.
    
    Args:
        cash_flows: List of cash flows (negative for outflows, positive for inflows)
        max_iterations: Maximum iterations for convergence
        
    Returns:
        float: IRR as decimal, or 0.0 if convergence fails
    """
    if len(cash_flows) < 2:
        return 0.0
    
    # Initial guess
    irr = 0.1
    
    for _ in range(max_iterations):
        npv = 0.0
        d_npv = 0.0
        
        for t, cf in enumerate(cash_flows):
            if cf == 0:
                continue
            discount = (1 + irr) ** t
            npv += cf / discount
            d_npv -= t * cf / (discount * (1 + irr))
        
        if abs(d_npv) < 1e-10:
            break
        
        new_irr = irr - npv / d_npv
        
        # Check convergence
        if abs(new_irr - irr) < 1e-10:
            irr = new_irr
            break
        
        irr = new_irr
        
        # Keep IRR in reasonable bounds
        if irr < -0.99:
            irr = -0.99
        elif irr > 10:
            irr = 10
    
    return irr


def calculate_lcoe(
    total_investment: float,
    annual_energy_kwh: float,
    lifetime_years: int = 25,
    degradation_rate: float = 0.005,
    discount_rate: float = 0.05,
    annual_maintenance_cost: float = 0.0,
) -> float:
    """Calculate Levelized Cost of Energy (LCOE).
    
    LCOE represents the average cost per kWh over the system lifetime,
    accounting for the time value of money.
    
    Args:
        total_investment: Total installed cost in USD
        annual_energy_kwh: First year energy production in kWh
        lifetime_years: System lifetime in years
        degradation_rate: Annual degradation rate
        discount_rate: Discount rate
        annual_maintenance_cost: Annual O&M cost in USD
        
    Returns:
        float: LCOE in USD/kWh
        
    Example:
        >>> lcoe = calculate_lcoe(5000, 7000, 25, 0.005, 0.05)
        >>> 0.03 < lcoe < 0.10  # Typical range
        True
    """
    if total_investment <= 0:
        raise ValueError("total_investment must be positive")
    if annual_energy_kwh <= 0:
        raise ValueError("annual_energy_kwh must be positive")
    if lifetime_years < 1:
        raise ValueError("lifetime_years must be at least 1")
    
    # Present value of costs
    pv_costs = total_investment
    for year in range(lifetime_years):
        pv_costs += annual_maintenance_cost / ((1 + discount_rate) ** year)
    
    # Present value of energy
    pv_energy = 0.0
    for year in range(lifetime_years):
        energy = annual_energy_kwh * (1 - degradation_rate) ** year
        pv_energy += energy / ((1 + discount_rate) ** year)
    
    return pv_costs / pv_energy if pv_energy > 0 else float('inf')


def calculate_payback_period(
    total_investment: float,
    annual_energy_kwh: float,
    electricity_rate: float,
    degradation_rate: float = 0.005,
    inflation_rate: float = 0.02,
    annual_maintenance_cost: float = 0.0,
) -> float:
    """Calculate simple payback period.
    
    The payback period is the time required for cumulative savings
    to equal the initial investment.
    
    Args:
        total_investment: Total installed cost in USD
        annual_energy_kwh: First year energy production in kWh
        electricity_rate: Cost of grid electricity in USD/kWh
        degradation_rate: Annual degradation rate
        inflation_rate: Annual electricity price inflation
        annual_maintenance_cost: Annual maintenance cost in USD
        
    Returns:
        float: Payback period in years
        
    Example:
        >>> payback = calculate_payback_period(5000, 7000, 0.12)
        >>> 5 < payback < 10  # Typical range
        True
    """
    if total_investment <= 0:
        raise ValueError("total_investment must be positive")
    if annual_energy_kwh <= 0:
        raise ValueError("annual_energy_kwh must be positive")
    if electricity_rate <= 0:
        raise ValueError("electricity_rate must be positive")
    
    cumulative = 0.0
    year = 0
    
    while cumulative < total_investment and year < 100:
        energy = annual_energy_kwh * (1 - degradation_rate) ** year
        rate = electricity_rate * (1 + inflation_rate) ** year
        annual_savings = energy * rate - annual_maintenance_cost
        cumulative += annual_savings
        year += 1
    
    if cumulative < total_investment:
        return float('inf')  # Never pays back
    
    # Interpolate for fractional year
    if year > 1:
        prev_cumulative = cumulative - (
            annual_energy_kwh * (1 - degradation_rate) ** (year - 1) *
            electricity_rate * (1 + inflation_rate) ** (year - 1) -
            annual_maintenance_cost
        )
        remaining = total_investment - prev_cumulative
        last_year_savings = cumulative - prev_cumulative
        fractional = remaining / last_year_savings if last_year_savings > 0 else 1
        return (year - 1) + fractional
    
    return float(year)


def compare_financial_scenarios(
    scenarios: Dict[str, Dict],
) -> Dict[str, FinancialResult]:
    """Compare multiple financial scenarios.
    
    Args:
        scenarios: Dictionary of scenario names to parameters.
                   Each scenario should have: total_investment, annual_energy_kwh,
                   electricity_rate, and optional other parameters.
        
    Returns:
        Dict[str, FinancialResult]: Results for each scenario
        
    Example:
        >>> scenarios = {
        ...     "option_a": {"total_investment": 5000, "annual_energy_kwh": 7000, 
        ...                  "electricity_rate": 0.12},
        ...     "option_b": {"total_investment": 6000, "annual_energy_kwh": 8000,
        ...                  "electricity_rate": 0.12}
        ... }
        >>> results = compare_financial_scenarios(scenarios)
        >>> len(results)
        2
    """
    results = {}
    
    for name, params in scenarios.items():
        required = ["total_investment", "annual_energy_kwh", "electricity_rate"]
        for req in required:
            if req not in params:
                raise ValueError(f"Scenario '{name}' missing required parameter: {req}")
        
        results[name] = calculate_roi(**params)
    
    return results
