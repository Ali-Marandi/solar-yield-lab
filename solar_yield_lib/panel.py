"""Photovoltaic panel type definitions and specifications.

This module provides predefined panel types with typical specifications
and allows users to define custom panel configurations.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum


class PanelTechnology(Enum):
    """Solar panel technology types."""
    MONOCRYSTALLINE = "monocrystalline"
    POLYCRYSTALLINE = "polycrystalline"
    THIN_FILM = "thin_film"
    PERC = "perc"  # Passivated Emitter and Rear Cell
    HETEROJUNCTION = "heterojunction"
    BIFACIAL = "bifacial"


@dataclass
class PanelType:
    """Definition of a photovoltaic panel type.
    
    Attributes:
        name: Human-readable name for the panel type
        technology: Panel technology type
        efficiency: Typical efficiency as decimal (0-1)
        temperature_coefficient: Power temperature coefficient (%/°C)
        degradation_rate: Annual degradation rate as decimal
        cost_per_watt: Typical cost in USD per watt
        lifespan_years: Expected operational lifespan
        bifacial_factor: For bifacial panels, additional gain from rear side (0-0.3)
    """
    name: str
    technology: PanelTechnology
    efficiency: float
    temperature_coefficient: float  # %/°C (typically -0.3 to -0.5)
    degradation_rate: float
    cost_per_watt: float  # USD/W
    lifespan_years: int = 25
    bifacial_factor: float = 0.0
    
    def __post_init__(self):
        """Validate panel specifications."""
        if not 0 < self.efficiency <= 1:
            raise ValueError(f"Efficiency must be between 0 and 1, got {self.efficiency}")
        if not -1 <= self.temperature_coefficient <= 0:
            raise ValueError(
                f"Temperature coefficient must be negative, got {self.temperature_coefficient}"
            )
        if not 0 <= self.degradation_rate < 1:
            raise ValueError(
                f"Degradation rate must be between 0 and 1, got {self.degradation_rate}"
            )
        if self.cost_per_watt <= 0:
            raise ValueError(f"Cost per watt must be positive, got {self.cost_per_watt}")
        if self.lifespan_years < 1:
            raise ValueError(f"Lifespan must be at least 1 year, got {self.lifespan_years}")
        if not 0 <= self.bifacial_factor <= 0.5:
            raise ValueError(
                f"Bifacial factor must be between 0 and 0.5, got {self.bifacial_factor}"
            )
    
    def adjusted_efficiency(self, temperature_celsius: float, 
                           reference_temp: float = 25.0) -> float:
        """Calculate efficiency adjusted for operating temperature.
        
        Args:
            temperature_celsius: Operating temperature in °C
            reference_temp: Reference temperature (STC is 25°C)
            
        Returns:
            float: Temperature-adjusted efficiency
        """
        temp_difference = temperature_celsius - reference_temp
        efficiency_loss = 1 + (self.temperature_coefficient / 100) * temp_difference
        return max(0, self.efficiency * efficiency_loss)
    
    def to_dict(self) -> Dict:
        """Convert panel specification to dictionary."""
        return {
            "name": self.name,
            "technology": self.technology.value,
            "efficiency": self.efficiency,
            "temperature_coefficient": self.temperature_coefficient,
            "degradation_rate": self.degradation_rate,
            "cost_per_watt": self.cost_per_watt,
            "lifespan_years": self.lifespan_years,
            "bifacial_factor": self.bifacial_factor,
        }


# Predefined panel specifications based on industry averages
PANEL_DATABASE: Dict[str, PanelType] = {
    "mono_standard": PanelType(
        name="Monocrystalline Standard",
        technology=PanelTechnology.MONOCRYSTALLINE,
        efficiency=0.20,
        temperature_coefficient=-0.4,
        degradation_rate=0.005,
        cost_per_watt=0.50,
        lifespan_years=25,
    ),
    "mono_premium": PanelType(
        name="Monocrystalline Premium",
        technology=PanelTechnology.MONOCRYSTALLINE,
        efficiency=0.23,
        temperature_coefficient=-0.35,
        degradation_rate=0.004,
        cost_per_watt=0.70,
        lifespan_years=30,
    ),
    "poly_standard": PanelType(
        name="Polycrystalline Standard",
        technology=PanelTechnology.POLYCRYSTALLINE,
        efficiency=0.17,
        temperature_coefficient=-0.45,
        degradation_rate=0.006,
        cost_per_watt=0.40,
        lifespan_years=25,
    ),
    "thin_film_cds": PanelType(
        name="Thin Film CdTe",
        technology=PanelTechnology.THIN_FILM,
        efficiency=0.16,
        temperature_coefficient=-0.25,
        degradation_rate=0.007,
        cost_per_watt=0.35,
        lifespan_years=20,
    ),
    "perc_premium": PanelType(
        name="PERC Premium",
        technology=PanelTechnology.PERC,
        efficiency=0.22,
        temperature_coefficient=-0.38,
        degradation_rate=0.0045,
        cost_per_watt=0.60,
        lifespan_years=25,
    ),
    "heterojunction": PanelType(
        name="Heterojunction (HJT)",
        technology=PanelTechnology.HETEROJUNCTION,
        efficiency=0.24,
        temperature_coefficient=-0.30,
        degradation_rate=0.0035,
        cost_per_watt=0.85,
        lifespan_years=30,
    ),
    "bifacial_mono": PanelType(
        name="Bifacial Monocrystalline",
        technology=PanelTechnology.BIFACIAL,
        efficiency=0.21,
        temperature_coefficient=-0.38,
        degradation_rate=0.0045,
        cost_per_watt=0.65,
        lifespan_years=25,
        bifacial_factor=0.15,  # 15% additional gain from rear side
    ),
}


def get_panel_specs(panel_id: str) -> PanelType:
    """Retrieve panel specifications by ID.
    
    Args:
        panel_id: Identifier for the panel type (e.g., 'mono_standard')
        
    Returns:
        PanelType: Panel specifications
        
    Raises:
        KeyError: If panel_id is not found in database
        
    Example:
        >>> panel = get_panel_specs('mono_premium')
        >>> panel.efficiency
        0.23
    """
    if panel_id not in PANEL_DATABASE:
        available = ", ".join(PANEL_DATABASE.keys())
        raise KeyError(
            f"Panel '{panel_id}' not found. Available panels: {available}"
        )
    return PANEL_DATABASE[panel_id]


def list_available_panels(
    technology: Optional[PanelTechnology] = None,
    min_efficiency: float = 0.0,
    max_cost: float = float('inf'),
) -> List[Dict]:
    """List available panel types with optional filtering.
    
    Args:
        technology: Filter by panel technology (optional)
        min_efficiency: Minimum efficiency threshold (optional)
        max_cost: Maximum cost per watt in USD (optional)
        
    Returns:
        List[Dict]: List of panel specifications matching criteria
        
    Example:
        >>> # Get all monocrystalline panels
        >>> panels = list_available_panels(technology=PanelTechnology.MONOCRYSTALLINE)
        >>> len(panels) > 0
        True
        
        >>> # Get panels with efficiency > 20%
        >>> panels = list_available_panels(min_efficiency=0.20)
        >>> all(p['efficiency'] >= 0.20 for p in panels)
        True
    """
    results = []
    
    for panel_id, panel in PANEL_DATABASE.items():
        # Apply filters
        if technology is not None and panel.technology != technology:
            continue
        if panel.efficiency < min_efficiency:
            continue
        if panel.cost_per_watt > max_cost:
            continue
        
        panel_dict = panel.to_dict()
        panel_dict["id"] = panel_id
        results.append(panel_dict)
    
    return results


def create_custom_panel(
    name: str,
    efficiency: float,
    temperature_coefficient: float = -0.4,
    degradation_rate: float = 0.005,
    cost_per_watt: float = 0.50,
    lifespan_years: int = 25,
    bifacial_factor: float = 0.0,
    technology: PanelTechnology = PanelTechnology.MONOCRYSTALLINE,
) -> PanelType:
    """Create a custom panel specification.
    
    Args:
        name: Custom name for the panel
        efficiency: Panel efficiency (0-1)
        temperature_coefficient: Temperature coefficient (%/°C), default -0.4
        degradation_rate: Annual degradation rate, default 0.005
        cost_per_watt: Cost in USD/W, default 0.50
        lifespan_years: Expected lifespan, default 25
        bifacial_factor: Bifacial gain factor, default 0.0
        technology: Panel technology type
        
    Returns:
        PanelType: Custom panel specification
        
    Example:
        >>> custom = create_custom_panel(
        ...     "My Custom Panel",
        ...     efficiency=0.21,
        ...     cost_per_watt=0.55
        ... )
        >>> custom.efficiency
        0.21
    """
    return PanelType(
        name=name,
        technology=technology,
        efficiency=efficiency,
        temperature_coefficient=temperature_coefficient,
        degradation_rate=degradation_rate,
        cost_per_watt=cost_per_watt,
        lifespan_years=lifespan_years,
        bifacial_factor=bifacial_factor,
    )


def compare_panels(panel_ids: List[str]) -> Dict:
    """Compare multiple panel types.
    
    Args:
        panel_ids: List of panel IDs to compare
        
    Returns:
        Dict: Comparison data including efficiency, cost, degradation, etc.
        
    Example:
        >>> comparison = compare_panels(['mono_standard', 'poly_standard'])
        >>> 'panels' in comparison
        True
    """
    panels = []
    for panel_id in panel_ids:
        panel = get_panel_specs(panel_id)
        panels.append({
            "id": panel_id,
            **panel.to_dict()
        })
    
    # Calculate comparison metrics
    if panels:
        best_efficiency = max(p["efficiency"] for p in panels)
        lowest_cost = min(p["cost_per_watt"] for p in panels)
        lowest_degradation = min(p["degradation_rate"] for p in panels)
        
        return {
            "panels": panels,
            "count": len(panels),
            "best_efficiency": best_efficiency,
            "lowest_cost": lowest_cost,
            "lowest_degradation": lowest_degradation,
        }
    
    return {"panels": [], "count": 0}
