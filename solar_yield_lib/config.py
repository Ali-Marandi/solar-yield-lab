"""Configuration management for solar yield calculations.

This module provides configuration classes and default settings for
customizing calculation behavior across the library.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional


@dataclass
class Config:
    """Configuration container for solar yield calculations.
    
    Attributes:
        performance_ratio: Default system performance ratio (0-1)
        degradation_rate: Default annual degradation rate (0-1)
        lifetime_years: Default system lifetime in years
        discount_rate: Default discount rate for financial calculations (0-1)
        inflation_rate: Default electricity price inflation rate (0-1)
        hours_per_year: Hours per year for capacity factor calculations
        temperature_reference: Reference temperature for STC (°C)
        irradiance_stc: Standard Test Condition irradiance (W/m²)
        include_monthly_breakdown: Whether to include monthly calculations by default
        decimal_precision: Number of decimal places for results
        currency: Default currency symbol for financial reports
        date_format: Date format for reports
    """
    performance_ratio: float = 0.8
    degradation_rate: float = 0.005
    lifetime_years: int = 25
    discount_rate: float = 0.05
    inflation_rate: float = 0.02
    hours_per_year: int = 8760
    temperature_reference: float = 25.0
    irradiance_stc: float = 1000.0  # W/m²
    include_monthly_breakdown: bool = True
    decimal_precision: int = 2
    currency: str = "USD"
    date_format: str = "%Y-%m-%d %H:%M:%S"
    
    def __post_init__(self):
        """Validate configuration values."""
        if not 0 < self.performance_ratio <= 1:
            raise ValueError(
                f"performance_ratio must be between 0 and 1, got {self.performance_ratio}"
            )
        if not 0 <= self.degradation_rate < 1:
            raise ValueError(
                f"degradation_rate must be between 0 and 1, got {self.degradation_rate}"
            )
        if self.lifetime_years < 1:
            raise ValueError(
                f"lifetime_years must be at least 1, got {self.lifetime_years}"
            )
        if self.discount_rate < 0:
            raise ValueError(
                f"discount_rate must be non-negative, got {self.discount_rate}"
            )
        if self.inflation_rate < 0:
            raise ValueError(
                f"inflation_rate must be non-negative, got {self.inflation_rate}"
            )
        if self.hours_per_year <= 0:
            raise ValueError(
                f"hours_per_year must be positive, got {self.hours_per_year}"
            )
        if self.decimal_precision < 0:
            raise ValueError(
                f"decimal_precision must be non-negative, got {self.decimal_precision}"
            )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            "performance_ratio": self.performance_ratio,
            "degradation_rate": self.degradation_rate,
            "lifetime_years": self.lifetime_years,
            "discount_rate": self.discount_rate,
            "inflation_rate": self.inflation_rate,
            "hours_per_year": self.hours_per_year,
            "temperature_reference": self.temperature_reference,
            "irradiance_stc": self.irradiance_stc,
            "include_monthly_breakdown": self.include_monthly_breakdown,
            "decimal_precision": self.decimal_precision,
            "currency": self.currency,
            "date_format": self.date_format,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Config":
        """Create Config from dictionary.
        
        Args:
            data: Dictionary with configuration values
            
        Returns:
            Config: Configuration object
            
        Example:
            >>> config = Config.from_dict({"performance_ratio": 0.85})
            >>> config.performance_ratio
            0.85
        """
        return cls(**{k: v for k, v in data.items() if hasattr(cls, k)})
    
    def update(self, **kwargs) -> "Config":
        """Create updated configuration.
        
        Args:
            **kwargs: Configuration values to update
            
        Returns:
            Config: New configuration with updates applied
            
        Example:
            >>> config = DEFAULT_CONFIG.update(performance_ratio=0.85)
            >>> config.performance_ratio
            0.85
        """
        new_values = self.to_dict()
        new_values.update(kwargs)
        return Config.from_dict(new_values)
    
    def validate_for_location(self, climate: str) -> None:
        """Validate configuration for specific climate conditions.
        
        Args:
            climate: Climate type ('tropical', 'arid', 'temperate', 'cold')
            
        Raises:
            ValueError: If configuration is inappropriate for climate
        """
        climate_recommendations = {
            "tropical": {"degradation_rate": (0, 0.008)},
            "arid": {"degradation_rate": (0, 0.007)},
            "temperate": {"degradation_rate": (0, 0.006)},
            "cold": {"degradation_rate": (0, 0.005)},
        }
        
        if climate not in climate_recommendations:
            return  # No validation for unknown climates
        
        rec = climate_recommendations[climate]
        for param, (min_val, max_val) in rec.items():
            current = getattr(self, param)
            if not (min_val <= current <= max_val):
                raise ValueError(
                    f"For {climate} climate, {param} should be between "
                    f"{min_val} and {max_val}, got {current}"
                )


# Default configuration instance
DEFAULT_CONFIG = Config()

# Predefined configurations for common scenarios
CONFIG_PRESETS: Dict[str, Config] = {
    "default": DEFAULT_CONFIG,
    
    "conservative": Config(
        performance_ratio=0.75,
        degradation_rate=0.007,
        lifetime_years=20,
        discount_rate=0.06,
        inflation_rate=0.015,
    ),
    
    "optimistic": Config(
        performance_ratio=0.85,
        degradation_rate=0.003,
        lifetime_years=30,
        discount_rate=0.04,
        inflation_rate=0.025,
    ),
    
    "commercial": Config(
        performance_ratio=0.82,
        degradation_rate=0.004,
        lifetime_years=25,
        discount_rate=0.05,
        inflation_rate=0.02,
    ),
    
    "residential": Config(
        performance_ratio=0.78,
        degradation_rate=0.005,
        lifetime_years=25,
        discount_rate=0.05,
        inflation_rate=0.02,
    ),
    
    "utility_scale": Config(
        performance_ratio=0.85,
        degradation_rate=0.004,
        lifetime_years=30,
        discount_rate=0.045,
        inflation_rate=0.02,
    ),
}


def get_config(preset: str = "default") -> Config:
    """Get configuration by preset name.
    
    Args:
        preset: Configuration preset name
        
    Returns:
        Config: Configuration object
        
    Raises:
        KeyError: If preset name is not found
        
    Example:
        >>> config = get_config("conservative")
        >>> config.performance_ratio
        0.75
    """
    if preset not in CONFIG_PRESETS:
        available = ", ".join(CONFIG_PRESETS.keys())
        raise KeyError(
            f"Config preset '{preset}' not found. Available: {available}"
        )
    return CONFIG_PRESETS[preset]


def list_config_presets() -> Dict[str, Dict[str, Any]]:
    """List all available configuration presets.
    
    Returns:
        Dict[str, Dict]: Preset names mapped to their configurations
        
    Example:
        >>> presets = list_config_presets()
        >>> "default" in presets
        True
    """
    return {name: config.to_dict() for name, config in CONFIG_PRESETS.items()}


@dataclass
class LocationConfig:
    """Location-specific configuration.
    
    Attributes:
        name: Location name
        latitude: Latitude in degrees
        longitude: Longitude in degrees
        timezone: Timezone offset from UTC
        elevation_m: Elevation in meters
        climate_zone: Climate classification
        average_temperature: Annual average temperature (°C)
        annual_irradiance: Annual solar irradiance (kWh/m²)
        monthly_irradiance: 12 monthly irradiance values (kWh/m²)
        electricity_rate: Local electricity rate (USD/kWh)
    """
    name: str
    latitude: float
    longitude: float
    timezone: float = 0.0
    elevation_m: float = 0.0
    climate_zone: str = "temperate"
    average_temperature: float = 15.0
    annual_irradiance: float = 1500.0
    monthly_irradiance: list = field(default_factory=lambda: [125.0] * 12)
    electricity_rate: float = 0.12
    
    def __post_init__(self):
        """Validate location configuration."""
        if not -90 <= self.latitude <= 90:
            raise ValueError(f"Latitude must be between -90 and 90, got {self.latitude}")
        if not -180 <= self.longitude <= 180:
            raise ValueError(
                f"Longitude must be between -180 and 180, got {self.longitude}"
            )
        if not -12 <= self.timezone <= 14:
            raise ValueError(f"Timezone must be between -12 and 14, got {self.timezone}")
        if len(self.monthly_irradiance) != 12:
            raise ValueError(
                f"monthly_irradiance must have 12 values, "
                f"got {len(self.monthly_irradiance)}"
            )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "timezone": self.timezone,
            "elevation_m": self.elevation_m,
            "climate_zone": self.climate_zone,
            "average_temperature": self.average_temperature,
            "annual_irradiance": self.annual_irradiance,
            "monthly_irradiance": self.monthly_irradiance,
            "electricity_rate": self.electricity_rate,
        }


# Predefined location configurations
LOCATIONS: Dict[str, LocationConfig] = {
    "phoenix_az": LocationConfig(
        name="Phoenix, Arizona",
        latitude=33.4484,
        longitude=-112.0740,
        timezone=-7.0,
        elevation_m=331,
        climate_zone="arid",
        average_temperature=23.9,
        annual_irradiance=2200,
        monthly_irradiance=[150, 170, 200, 230, 250, 240, 220, 210, 190, 170, 150, 140],
        electricity_rate=0.13,
    ),
    
    "berlin_de": LocationConfig(
        name="Berlin, Germany",
        latitude=52.5200,
        longitude=13.4050,
        timezone=1.0,
        elevation_m=34,
        climate_zone="temperate",
        average_temperature=10.3,
        annual_irradiance=1100,
        monthly_irradiance=[40, 60, 100, 130, 160, 170, 165, 145, 110, 70, 45, 35],
        electricity_rate=0.40,
    ),
    
    "sydney_au": LocationConfig(
        name="Sydney, Australia",
        latitude=-33.8688,
        longitude=151.2093,
        timezone=10.0,
        elevation_m=58,
        climate_zone="temperate",
        average_temperature=18.6,
        annual_irradiance=1600,
        monthly_irradiance=[200, 180, 160, 130, 110, 100, 105, 125, 150, 175, 190, 205],
        electricity_rate=0.25,
    ),
    
    "tokyo_jp": LocationConfig(
        name="Tokyo, Japan",
        latitude=35.6762,
        longitude=139.6503,
        timezone=9.0,
        elevation_m=40,
        climate_zone="temperate",
        average_temperature=15.4,
        annual_irradiance=1400,
        monthly_irradiance=[110, 120, 140, 150, 160, 140, 150, 165, 135, 125, 115, 105],
        electricity_rate=0.20,
    ),
}


def get_location(location_id: str) -> LocationConfig:
    """Get location configuration by ID.
    
    Args:
        location_id: Location identifier
        
    Returns:
        LocationConfig: Location configuration
        
    Raises:
        KeyError: If location_id is not found
    """
    if location_id not in LOCATIONS:
        available = ", ".join(LOCATIONS.keys())
        raise KeyError(
            f"Location '{location_id}' not found. Available: {available}"
        )
    return LOCATIONS[location_id]


def list_locations() -> Dict[str, Dict[str, Any]]:
    """List all available locations.
    
    Returns:
        Dict[str, Dict]: Location IDs mapped to their configurations
    """
    return {name: loc.to_dict() for name, loc in LOCATIONS.items()}
