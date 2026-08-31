"""Data export functionality for solar yield calculations.

This module provides functions for exporting calculation results to JSON, CSV,
and generating comprehensive reports.
"""

import json
import csv
from dataclasses import dataclass, asdict
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from io import StringIO


@dataclass
class YieldReport:
    """Comprehensive yield report container.
    
    Attributes:
        timestamp: Report generation timestamp
        location: Location description
        system_capacity_kw: Installed capacity in kW
        panel_area_m2: Total panel area
        annual_energy_kwh: Annual energy production
        monthly_energy_kwh: Monthly breakdown (12 values)
        lifetime_energy_kwh: Total lifetime production
        capacity_factor: System capacity factor
        financial_summary: Optional financial analysis dict
        panel_info: Optional panel specification dict
        assumptions: Dictionary of calculation assumptions
    """
    timestamp: str
    location: str
    system_capacity_kw: float
    panel_area_m2: float
    annual_energy_kwh: float
    monthly_energy_kwh: Optional[List[float]]
    lifetime_energy_kwh: float
    capacity_factor: float
    financial_summary: Optional[Dict[str, Any]]
    panel_info: Optional[Dict[str, Any]]
    assumptions: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert report to dictionary."""
        return {
            "timestamp": self.timestamp,
            "location": self.location,
            "system_capacity_kw": self.system_capacity_kw,
            "panel_area_m2": self.panel_area_m2,
            "annual_energy_kwh": self.annual_energy_kwh,
            "monthly_energy_kwh": self.monthly_energy_kwh,
            "lifetime_energy_kwh": self.lifetime_energy_kwh,
            "capacity_factor": self.capacity_factor,
            "financial_summary": self.financial_summary,
            "panel_info": self.panel_info,
            "assumptions": self.assumptions,
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert report to JSON string."""
        return json.dumps(self.to_dict(), indent=indent)
    
    def summary(self) -> str:
        """Generate human-readable summary."""
        lines = [
            "=" * 60,
            "SOLAR YIELD REPORT",
            "=" * 60,
            f"Generated: {self.timestamp}",
            f"Location: {self.location}",
            "",
            "SYSTEM SPECIFICATIONS:",
            f"  Capacity: {self.system_capacity_kw:.2f} kW",
            f"  Panel Area: {self.panel_area_m2:.1f} m²",
            "",
            "ENERGY PRODUCTION:",
            f"  Annual: {self.annual_energy_kwh:,.0f} kWh",
            f"  Lifetime: {self.lifetime_energy_kwh:,.0f} kWh",
            f"  Capacity Factor: {self.capacity_factor:.1%}",
        ]
        
        if self.monthly_energy_kwh:
            lines.append("")
            lines.append("MONTHLY BREAKDOWN (kWh):")
            months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            for month, energy in zip(months, self.monthly_energy_kwh):
                lines.append(f"  {month}: {energy:,.0f}")
        
        if self.financial_summary:
            lines.append("")
            lines.append("FINANCIAL SUMMARY:")
            for key, value in self.financial_summary.items():
                if isinstance(value, float):
                    lines.append(f"  {key.replace('_', ' ').title()}: ${value:,.2f}")
                elif isinstance(value, int):
                    lines.append(f"  {key.replace('_', ' ').title()}: {value}")
                else:
                    lines.append(f"  {key.replace('_', ' ').title()}: {value}")
        
        if self.panel_info:
            lines.append("")
            lines.append("PANEL INFORMATION:")
            for key, value in self.panel_info.items():
                lines.append(f"  {key.replace('_', ' ').title()}: {value}")
        
        lines.append("")
        lines.append("ASSUMPTIONS:")
        for key, value in self.assumptions.items():
            lines.append(f"  {key}: {value}")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)


def export_to_json(
    data: Union[Dict, List, YieldReport],
    filepath: Optional[str] = None,
    indent: int = 2,
) -> str:
    """Export data to JSON format.
    
    Args:
        data: Data to export (dict, list, or YieldReport)
        filepath: Optional file path to write. If None, returns string.
        indent: JSON indentation level
        
    Returns:
        str: JSON string representation
        
    Raises:
        TypeError: If data type is not supported
        
    Example:
        >>> data = {"annual_energy": 5000, "capacity": 5}
        >>> json_str = export_to_json(data)
        >>> "annual_energy" in json_str
        True
    """
    # Convert YieldReport to dict
    if isinstance(data, YieldReport):
        data = data.to_dict()
    elif hasattr(data, 'to_dict'):
        data = data.to_dict()
    elif isinstance(data, list):
        data = [
            item.to_dict() if hasattr(item, 'to_dict') else item
            for item in data
        ]
    elif not isinstance(data, dict):
        raise TypeError(f"Unsupported data type: {type(data)}")
    
    json_str = json.dumps(data, indent=indent, default=str)
    
    if filepath:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(json_str)
    
    return json_str


def export_to_csv(
    data: Union[List[Dict], Dict[str, List]],
    filepath: Optional[str] = None,
) -> str:
    """Export data to CSV format.
    
    Args:
        data: Data to export. Can be:
              - List of dictionaries (each dict becomes a row)
              - Dictionary with list values (keys become headers)
        filepath: Optional file path to write. If None, returns string.
        
    Returns:
        str: CSV string representation
        
    Raises:
        TypeError: If data type is not supported
        ValueError: If data structure is invalid
        
    Example:
        >>> data = [
        ...     {"month": "Jan", "energy": 400},
        ...     {"month": "Feb", "energy": 450}
        ... ]
        >>> csv_str = export_to_csv(data)
        >>> "month" in csv_str and "energy" in csv_str
        True
    """
    output = StringIO()
    
    if isinstance(data, list):
        if not data:
            return ""
        
        # List of dicts - each dict is a row
        if not all(isinstance(item, dict) for item in data):
            raise TypeError("All list items must be dictionaries")
        
        # Get all unique keys for headers
        fieldnames = set()
        for item in data:
            fieldnames.update(item.keys())
        fieldnames = sorted(fieldnames)
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
        
    elif isinstance(data, dict):
        # Dict with list values - keys are headers
        if not all(isinstance(v, (list, tuple)) for v in data.values()):
            raise TypeError("All dict values must be lists")
        
        # Ensure all lists have same length
        lengths = [len(v) for v in data.values()]
        if len(set(lengths)) > 1:
            raise ValueError("All lists must have the same length")
        
        if not data:
            return ""
        
        fieldnames = list(data.keys())
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        # Write rows
        for i in range(lengths[0]):
            row = {key: data[key][i] for key in fieldnames}
            writer.writerow(row)
    else:
        raise TypeError(f"Unsupported data type: {type(data)}")
    
    csv_str = output.getvalue()
    output.close()
    
    if filepath:
        with open(filepath, 'w', encoding='utf-8', newline='') as f:
            f.write(csv_str)
    
    return csv_str


def create_yield_report(
    location: str,
    system_capacity_kw: float,
    panel_area_m2: float,
    annual_energy_kwh: float,
    monthly_energy_kwh: Optional[List[float]],
    lifetime_years: int,
    degradation_rate: float,
    capacity_factor: float,
    financial_data: Optional[Dict[str, Any]] = None,
    panel_info: Optional[Dict[str, Any]] = None,
    additional_assumptions: Optional[Dict[str, Any]] = None,
) -> YieldReport:
    """Create a comprehensive yield report.
    
    Args:
        location: Location description
        system_capacity_kw: Installed capacity in kW
        panel_area_m2: Total panel area in m²
        annual_energy_kwh: Annual energy production in kWh
        monthly_energy_kwh: Monthly breakdown (12 values) or None
        lifetime_years: System lifetime in years
        degradation_rate: Annual degradation rate
        capacity_factor: System capacity factor
        financial_data: Optional financial analysis results
        panel_info: Optional panel specifications
        additional_assumptions: Additional assumption key-value pairs
        
    Returns:
        YieldReport: Comprehensive report object
        
    Example:
        >>> report = create_yield_report(
        ...     location="Phoenix, AZ",
        ...     system_capacity_kw=5.0,
        ...     panel_area_m2=30,
        ...     annual_energy_kwh=8500,
        ...     monthly_energy_kwh=[600]*12,
        ...     lifetime_years=25,
        ...     degradation_rate=0.005,
        ...     capacity_factor=0.19
        ... )
        >>> report.location
        'Phoenix, AZ'
    """
    # Calculate lifetime energy (simplified geometric series)
    first_year = annual_energy_kwh
    if degradation_rate == 0:
        lifetime_energy = first_year * lifetime_years
    else:
        r = 1 - degradation_rate
        lifetime_energy = first_year * (1 - r ** lifetime_years) / degradation_rate
    
    # Build assumptions
    assumptions = {
        "lifetime_years": lifetime_years,
        "degradation_rate": degradation_rate,
        "performance_ratio": 0.8,  # Default assumption
    }
    
    if additional_assumptions:
        assumptions.update(additional_assumptions)
    
    return YieldReport(
        timestamp=datetime.now().isoformat(),
        location=location,
        system_capacity_kw=system_capacity_kw,
        panel_area_m2=panel_area_m2,
        annual_energy_kwh=annual_energy_kwh,
        monthly_energy_kwh=monthly_energy_kwh,
        lifetime_energy_kwh=lifetime_energy,
        capacity_factor=capacity_factor,
        financial_summary=financial_data,
        panel_info=panel_info,
        assumptions=assumptions,
    )


def export_monthly_data(
    monthly_energy: List[float],
    filepath: Optional[str] = None,
    format: str = "csv",
) -> str:
    """Export monthly energy data.
    
    Args:
        monthly_energy: List of 12 monthly energy values (kWh)
        filepath: Optional output file path
        format: Export format ('csv' or 'json')
        
    Returns:
        str: Exported data string
        
    Raises:
        ValueError: If monthly_energy doesn't have 12 values
        ValueError: If format is not supported
        
    Example:
        >>> data = [400, 450, 500, 550, 600, 650, 640, 620, 580, 520, 460, 420]
        >>> exported = export_monthly_data(data, format='json')
        >>> "January" in exported
        True
    """
    if len(monthly_energy) != 12:
        raise ValueError(f"monthly_energy must have 12 values, got {len(monthly_energy)}")
    
    months = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ]
    
    if format.lower() == "csv":
        data = [{"month": m, "energy_kwh": e} for m, e in zip(months, monthly_energy)]
        return export_to_csv(data, filepath)
    
    elif format.lower() == "json":
        data = {m: e for m, e in zip(months, monthly_energy)}
        data["total_annual"] = sum(monthly_energy)
        data["average_monthly"] = sum(monthly_energy) / 12
        return export_to_json(data, filepath)
    
    else:
        raise ValueError(f"Unsupported format: {format}. Use 'csv' or 'json'.")
