"""Comprehensive test suite for Solar Yield Lab v2.0.

This module contains unit tests for all library components including
core calculations, panel specifications, financial analysis, data export,
and configuration management.
"""

import unittest
import json
import os
import tempfile
from math import isclose

from solar_yield_lib.core import (
    annual_energy,
    capacity_factor,
    monthly_energy,
    daily_energy,
    lifetime_energy,
    specific_yield,
    EnergyResult,
)
from solar_yield_lib.panel import (
    PanelType,
    PanelTechnology,
    get_panel_specs,
    list_available_panels,
    create_custom_panel,
    compare_panels,
    PANEL_DATABASE,
)
from solar_yield_lib.financial import (
    calculate_roi,
    calculate_lcoe,
    calculate_payback_period,
    FinancialResult,
    compare_financial_scenarios,
)
from solar_yield_lib.exporter import (
    YieldReport,
    export_to_json,
    export_to_csv,
    create_yield_report,
    export_monthly_data,
)
from solar_yield_lib.config import (
    Config,
    DEFAULT_CONFIG,
    get_config,
    list_config_presets,
    LocationConfig,
    get_location,
    CONFIG_PRESETS,
    list_locations,
)


class TestCoreCalculations(unittest.TestCase):
    """Test core energy calculation functions."""
    
    def test_annual_energy_basic(self):
        """Test basic annual energy calculation."""
        result = annual_energy(10, 0.20, 1800, 0.8)
        self.assertAlmostEqual(result, 2880.0, places=5)
    
    def test_annual_energy_with_degradation(self):
        """Test annual energy with degradation."""
        result = annual_energy(10, 0.20, 1800, 0.8, years=1, degradation_rate=0.005)
        self.assertAlmostEqual(result, 2865.6, places=5)
    
    def test_annual_energy_zero_years(self):
        """Test that zero years returns first year value."""
        result_0 = annual_energy(10, 0.20, 1800, 0.8, years=0)
        result_no_years = annual_energy(10, 0.20, 1800, 0.8)
        self.assertEqual(result_0, result_no_years)
    
    def test_annual_energy_invalid_inputs(self):
        """Test validation of invalid inputs."""
        with self.assertRaises(ValueError):
            annual_energy(-10, 0.20, 1800, 0.8)  # Negative area
        
        with self.assertRaises(ValueError):
            annual_energy(10, 1.5, 1800, 0.8)  # Efficiency > 1
        
        with self.assertRaises(ValueError):
            annual_energy(10, 0.20, -1800, 0.8)  # Negative irradiance
    
    def test_capacity_factor_basic(self):
        """Test basic capacity factor calculation."""
        result = capacity_factor(1752, 1)
        self.assertAlmostEqual(result, 0.2, places=5)
    
    def test_capacity_factor_typical_range(self):
        """Test capacity factor is in typical PV range."""
        cf = capacity_factor(1500 * 5, 5)  # 5kW system, 1500 kWh/kW
        self.assertTrue(0.1 <= cf <= 0.25, f"CF {cf} outside typical range")
    
    def test_capacity_factor_invalid_inputs(self):
        """Test capacity factor input validation."""
        with self.assertRaises(ValueError):
            capacity_factor(-100, 1)  # Negative energy
        
        with self.assertRaises(ValueError):
            capacity_factor(1000, 0)  # Zero rated power
    
    def test_monthly_energy(self):
        """Test monthly energy calculation."""
        irradiance = [100, 120, 150, 180, 200, 220, 210, 190, 160, 130, 110, 90]
        result = monthly_energy(10, 0.20, irradiance, 0.8)
        
        self.assertEqual(len(result), 12)
        # Account for degradation effect in first year (small reduction each month)
        expected_sum = sum(irradiance) * 10 * 0.20 * 0.8
        self.assertAlmostEqual(sum(result), expected_sum, delta=50)
    
    def test_monthly_energy_invalid_count(self):
        """Test monthly energy with wrong number of months."""
        with self.assertRaises(ValueError):
            monthly_energy(10, 0.20, [100] * 11, 0.8)  # Only 11 months
    
    def test_daily_energy(self):
        """Test daily energy calculation."""
        result = daily_energy(10, 0.20, 5.0, 0.8)
        self.assertAlmostEqual(result, 8.0, places=5)
    
    def test_lifetime_energy(self):
        """Test lifetime energy calculation."""
        result = lifetime_energy(10, 0.20, 1800, 0.8, 25, 0.005)
        
        # Should be less than 25 * first_year due to degradation
        first_year = annual_energy(10, 0.20, 1800, 0.8)
        self.assertTrue(result < first_year * 25)
        self.assertTrue(result > first_year * 20)  # But not too much less
    
    def test_lifetime_energy_no_degradation(self):
        """Test lifetime energy with zero degradation."""
        result = lifetime_energy(10, 0.20, 1800, 0.8, 25, 0.0)
        first_year = annual_energy(10, 0.20, 1800, 0.8)
        self.assertAlmostEqual(result, first_year * 25, places=2)
    
    def test_specific_yield(self):
        """Test specific yield calculation."""
        result = specific_yield(1500, 1)
        self.assertEqual(result, 1500.0)
    
    def test_specific_yield_invalid(self):
        """Test specific yield input validation."""
        with self.assertRaises(ValueError):
            specific_yield(-100, 1)
        
        with self.assertRaises(ValueError):
            specific_yield(1000, 0)


class TestPanelTypes(unittest.TestCase):
    """Test panel type definitions and specifications."""
    
    def test_get_panel_specs(self):
        """Test retrieving panel specifications."""
        panel = get_panel_specs('mono_standard')
        self.assertEqual(panel.efficiency, 0.20)
        self.assertEqual(panel.technology, PanelTechnology.MONOCRYSTALLINE)
    
    def test_panel_temperature_adjustment(self):
        """Test temperature-adjusted efficiency."""
        panel = get_panel_specs('mono_standard')
        
        # At reference temperature, efficiency should be unchanged
        eff_25c = panel.adjusted_efficiency(25.0)
        self.assertAlmostEqual(eff_25c, panel.efficiency, places=5)
        
        # At higher temperature, efficiency should decrease
        eff_45c = panel.adjusted_efficiency(45.0)
        self.assertTrue(eff_45c < panel.efficiency)
    
    def test_list_available_panels(self):
        """Test listing panels with filters."""
        # All panels
        all_panels = list_available_panels()
        self.assertTrue(len(all_panels) > 0)
        
        # Filter by technology
        mono_panels = list_available_panels(technology=PanelTechnology.MONOCRYSTALLINE)
        self.assertTrue(all(p['technology'] == 'monocrystalline' for p in mono_panels))
        
        # Filter by efficiency
        high_eff = list_available_panels(min_efficiency=0.22)
        self.assertTrue(all(p['efficiency'] >= 0.22 for p in high_eff))
    
    def test_create_custom_panel(self):
        """Test creating custom panel."""
        custom = create_custom_panel(
            "Test Panel",
            efficiency=0.21,
            cost_per_watt=0.55
        )
        self.assertEqual(custom.name, "Test Panel")
        self.assertEqual(custom.efficiency, 0.21)
    
    def test_compare_panels(self):
        """Test panel comparison."""
        comparison = compare_panels(['mono_standard', 'poly_standard'])
        self.assertEqual(comparison['count'], 2)
        self.assertIn('best_efficiency', comparison)
    
    def test_panel_validation(self):
        """Test panel specification validation."""
        with self.assertRaises(ValueError):
            PanelType(
                name="Invalid",
                technology=PanelTechnology.MONOCRYSTALLINE,
                efficiency=1.5,  # > 1
                temperature_coefficient=-0.4,
                degradation_rate=0.005,
                cost_per_watt=0.50,
            )


class TestFinancialAnalysis(unittest.TestCase):
    """Test financial calculation functions."""
    
    def test_calculate_roi_basic(self):
        """Test basic ROI calculation."""
        result = calculate_roi(
            total_investment=5000,
            annual_energy_kwh=7000,
            electricity_rate=0.12
        )
        
        self.assertTrue(result.roi > 0)
        self.assertTrue(result.payback_years < 30)
        self.assertTrue(result.lcoe > 0)
    
    def test_calculate_roi_comprehensive(self):
        """Test ROI with all parameters."""
        result = calculate_roi(
            total_investment=10000,
            annual_energy_kwh=12000,
            electricity_rate=0.15,
            lifetime_years=25,
            degradation_rate=0.005,
            discount_rate=0.05,
            annual_maintenance_cost=100,
            inflation_rate=0.02
        )
        
        self.assertIsInstance(result, FinancialResult)
        self.assertTrue(result.net_present_value > -10000)  # Should have some value
    
    def test_calculate_lcoe(self):
        """Test LCOE calculation."""
        lcoe = calculate_lcoe(5000, 7000, 25, 0.005, 0.05)
        
        # LCOE should be positive and typically between 0.03-0.10 USD/kWh
        self.assertTrue(0.01 < lcoe < 0.20)
    
    def test_calculate_payback_period(self):
        """Test payback period calculation."""
        payback = calculate_payback_period(5000, 7000, 0.12)
        
        # Payback should be positive and typically 5-15 years
        self.assertTrue(0 < payback < 30)
    
    def test_financial_result_to_dict(self):
        """Test FinancialResult conversion to dict."""
        result = calculate_roi(5000, 7000, 0.12)
        result_dict = result.to_dict()
        
        self.assertIn('total_investment_usd', result_dict)
        self.assertIn('roi_percent', result_dict)
        self.assertIn('payback_years', result_dict)
    
    def test_compare_financial_scenarios(self):
        """Test comparing multiple scenarios."""
        scenarios = {
            "option_a": {
                "total_investment": 5000,
                "annual_energy_kwh": 7000,
                "electricity_rate": 0.12
            },
            "option_b": {
                "total_investment": 6000,
                "annual_energy_kwh": 8500,
                "electricity_rate": 0.12
            }
        }
        
        results = compare_financial_scenarios(scenarios)
        self.assertEqual(len(results), 2)
        self.assertIn("option_a", results)
        self.assertIn("option_b", results)
    
    def test_financial_invalid_inputs(self):
        """Test financial calculation input validation."""
        with self.assertRaises(ValueError):
            calculate_roi(-100, 1000, 0.10)  # Negative investment
        
        with self.assertRaises(ValueError):
            calculate_lcoe(5000, -100, 25)  # Negative energy


class TestDataExport(unittest.TestCase):
    """Test data export functionality."""
    
    def test_export_to_json_dict(self):
        """Test exporting dictionary to JSON."""
        data = {"annual_energy": 5000, "capacity": 5.0}
        json_str = export_to_json(data)
        
        parsed = json.loads(json_str)
        self.assertEqual(parsed['annual_energy'], 5000)
    
    def test_export_to_json_file(self):
        """Test exporting JSON to file."""
        data = {"test": "value"}
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            filepath = f.name
        
        try:
            export_to_json(data, filepath)
            
            with open(filepath, 'r') as f:
                content = json.load(f)
            
            self.assertEqual(content['test'], 'value')
        finally:
            if os.path.exists(filepath):
                os.unlink(filepath)
    
    def test_export_to_csv(self):
        """Test exporting data to CSV."""
        data = [
            {"month": "Jan", "energy": 400},
            {"month": "Feb", "energy": 450}
        ]
        csv_str = export_to_csv(data)
        
        self.assertIn("month", csv_str)
        self.assertIn("energy", csv_str)
        self.assertIn("Jan", csv_str)
    
    def test_yield_report_creation(self):
        """Test creating yield report."""
        report = create_yield_report(
            location="Test City",
            system_capacity_kw=5.0,
            panel_area_m2=30,
            annual_energy_kwh=8500,
            monthly_energy_kwh=[700] * 12,
            lifetime_years=25,
            degradation_rate=0.005,
            capacity_factor=0.19
        )
        
        self.assertEqual(report.location, "Test City")
        self.assertEqual(report.system_capacity_kw, 5.0)
        self.assertIsNotNone(report.timestamp)
    
    def test_yield_report_summary(self):
        """Test yield report summary generation."""
        report = create_yield_report(
            location="Phoenix",
            system_capacity_kw=5.0,
            panel_area_m2=30,
            annual_energy_kwh=8500,
            monthly_energy_kwh=None,
            lifetime_years=25,
            degradation_rate=0.005,
            capacity_factor=0.19
        )
        
        summary = report.summary()
        self.assertIn("Phoenix", summary)
        self.assertIn("SOLAR YIELD REPORT", summary)
    
    def test_export_monthly_data(self):
        """Test exporting monthly data."""
        monthly = [400, 450, 500, 550, 600, 650, 640, 620, 580, 520, 460, 420]
        
        # Test JSON format
        json_output = export_monthly_data(monthly, format='json')
        parsed = json.loads(json_output)
        self.assertIn("January", parsed)
        self.assertIn("total_annual", parsed)
        
        # Test CSV format
        csv_output = export_monthly_data(monthly, format='csv')
        self.assertIn("January", csv_output)
    
    def test_export_monthly_invalid(self):
        """Test monthly export with invalid data."""
        with self.assertRaises(ValueError):
            export_monthly_data([400] * 11)  # Only 11 months


class TestConfiguration(unittest.TestCase):
    """Test configuration management."""
    
    def test_default_config(self):
        """Test default configuration values."""
        config = DEFAULT_CONFIG
        
        self.assertEqual(config.performance_ratio, 0.8)
        self.assertEqual(config.degradation_rate, 0.005)
        self.assertEqual(config.lifetime_years, 25)
    
    def test_config_from_dict(self):
        """Test creating config from dictionary."""
        data = {"performance_ratio": 0.85, "discount_rate": 0.06}
        config = Config.from_dict(data)
        
        self.assertEqual(config.performance_ratio, 0.85)
        self.assertEqual(config.discount_rate, 0.06)
        # Default value should be preserved
        self.assertEqual(config.lifetime_years, 25)
    
    def test_config_update(self):
        """Test updating configuration."""
        original = DEFAULT_CONFIG
        updated = original.update(performance_ratio=0.85)
        
        self.assertEqual(updated.performance_ratio, 0.85)
        # Original should be unchanged
        self.assertEqual(original.performance_ratio, 0.8)
    
    def test_get_config_preset(self):
        """Test getting configuration presets."""
        conservative = get_config("conservative")
        self.assertEqual(conservative.performance_ratio, 0.75)
        
        optimistic = get_config("optimistic")
        self.assertEqual(optimistic.performance_ratio, 0.85)
    
    def test_list_config_presets(self):
        """Test listing configuration presets."""
        presets = list_config_presets()
        
        self.assertIn("default", presets)
        self.assertIn("conservative", presets)
        self.assertTrue(len(presets) >= 5)
    
    def test_location_config(self):
        """Test location configuration."""
        location = get_location("phoenix_az")
        
        self.assertEqual(location.name, "Phoenix, Arizona")
        self.assertAlmostEqual(location.latitude, 33.4484, places=3)
        self.assertEqual(len(location.monthly_irradiance), 12)
    
    def test_list_locations(self):
        """Test listing available locations."""
        locations = list_locations()
        
        self.assertIn("phoenix_az", locations)
        self.assertIn("berlin_de", locations)
    
    def test_config_validation(self):
        """Test configuration validation."""
        with self.assertRaises(ValueError):
            Config(performance_ratio=1.5)  # > 1
        
        with self.assertRaises(ValueError):
            Config(lifetime_years=0)  # < 1


class TestBackwardCompatibility(unittest.TestCase):
    """Test backward compatibility with original solar_yield module."""
    
    def test_original_annual_energy(self):
        """Test that original annual_energy signature still works."""
        # Import from original location for compatibility
        from solar_yield import annual_energy as original_annual_energy
        
        result = original_annual_energy(10, 0.20, 1800, 0.8)
        self.assertAlmostEqual(result, 2880.0, places=5)
    
    def test_original_capacity_factor(self):
        """Test that original capacity_factor signature still works."""
        from solar_yield import capacity_factor as original_cf
        
        result = original_cf(1752, 1)
        self.assertAlmostEqual(result, 0.2, places=5)


def run_tests():
    """Run all tests and return results."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    test_classes = [
        TestCoreCalculations,
        TestPanelTypes,
        TestFinancialAnalysis,
        TestDataExport,
        TestConfiguration,
        TestBackwardCompatibility,
    ]
    
    for test_class in test_classes:
        tests = loader.loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    runner = unittest.TextTestRunner(verbosity=2)
    return runner.run(suite)


if __name__ == '__main__':
    unittest.main()
