#!/usr/bin/env python3
"""Command-line interface for Solar Yield Lab.

This module provides a comprehensive CLI for performing solar yield calculations,
financial analysis, and generating reports from the command line.
"""

import argparse
import json
import sys
from typing import Optional

from solar_yield_lib.core import (
    annual_energy,
    monthly_energy,
    daily_energy,
    lifetime_energy,
    capacity_factor,
    specific_yield,
)
from solar_yield_lib.panel import get_panel_specs, list_available_panels, PanelType
from solar_yield_lib.financial import calculate_roi, calculate_lcoe, calculate_payback_period
from solar_yield_lib.exporter import export_to_json, export_to_csv, YieldReport
from solar_yield_lib.config import Config, DEFAULT_CONFIG


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="solar-yield",
        description="Solar Yield Lab - Comprehensive PV Energy Yield Calculator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic annual energy calculation
  solar-yield calculate --area 10 --efficiency 0.20 --irradiance 1800

  # Financial analysis with ROI
  solar-yield financial --investment 5000 --annual-energy 7000 --rate 0.12

  # List available panel types
  solar-yield panels --list

  # Get specs for a specific panel
  solar-yield panels --panel mono_premium

  # Generate comprehensive report
  solar-yield report --area 10 --panel mono_premium --investment 5000 --output report.json
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Calculate subcommand
    calc_parser = subparsers.add_parser("calculate", help="Perform energy calculations")
    calc_parser.add_argument("--area", type=float, required=True, help="Panel area in m²")
    calc_parser.add_argument("--efficiency", type=float, required=True, help="Panel efficiency (0-1)")
    calc_parser.add_argument("--irradiance", type=float, required=True, help="Annual irradiance in kWh/m²")
    calc_parser.add_argument("--pr", type=float, default=0.8, help="Performance ratio (default: 0.8)")
    calc_parser.add_argument("--rated-power", type=float, help="Rated power in kW (optional)")
    calc_parser.add_argument("--lifetime", type=int, default=25, help="System lifetime in years (default: 25)")
    calc_parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format")

    # Financial subcommand
    fin_parser = subparsers.add_parser("financial", help="Perform financial analysis")
    fin_parser.add_argument("--investment", type=float, required=True, help="Total investment in $")
    fin_parser.add_argument("--annual-energy", type=float, required=True, help="Annual energy production in kWh")
    fin_parser.add_argument("--rate", type=float, required=True, help="Electricity rate in $/kWh")
    fin_parser.add_argument("--lifetime", type=int, default=25, help="System lifetime in years (default: 25)")
    fin_parser.add_argument("--discount-rate", type=float, default=0.05, help="Discount rate (default: 0.05)")
    fin_parser.add_argument("--om-cost", type=float, default=0.01, help="O&M cost per kWh (default: 0.01)")
    fin_parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format")

    # Panels subcommand
    panel_parser = subparsers.add_parser("panels", help="Panel database operations")
    panel_parser.add_argument("--list", action="store_true", help="List all available panels")
    panel_parser.add_argument("--panel", type=str, help="Get specifications for a specific panel")
    panel_parser.add_argument("--technology", type=str, help="Filter panels by technology")

    # Report subcommand
    report_parser = subparsers.add_parser("report", help="Generate comprehensive report")
    report_parser.add_argument("--area", type=float, required=True, help="Panel area in m²")
    report_parser.add_argument("--panel", type=str, default="mono_premium", help="Panel type (default: mono_premium)")
    report_parser.add_argument("--irradiance", type=float, default=1800, help="Annual irradiance in kWh/m² (default: 1800)")
    report_parser.add_argument("--investment", type=float, required=True, help="Total investment in $")
    report_parser.add_argument("--rate", type=float, default=0.12, help="Electricity rate in $/kWh (default: 0.12)")
    report_parser.add_argument("--output", type=str, required=True, help="Output file path")
    report_parser.add_argument("--format", choices=["json", "csv"], default="json", help="Output format")

    # Version
    parser.add_argument("--version", action="version", version="%(prog)s 2.0.0")

    return parser.parse_args()


def cmd_calculate(args: argparse.Namespace) -> int:
    """Execute energy calculations."""
    try:
        kwh = annual_energy(args.area, args.efficiency, args.irradiance, args.pr)
        
        result = {
            "annual_energy_kwh": round(kwh, 2),
            "parameters": {
                "area_m2": args.area,
                "efficiency": args.efficiency,
                "irradiance_kwh_m2": args.irradiance,
                "performance_ratio": args.pr,
            }
        }

        if args.rated_power:
            cf = capacity_factor(kwh, args.rated_power)
            result["capacity_factor"] = round(cf, 4)
            result["rated_power_kw"] = args.rated_power

        result["lifetime_energy_kwh"] = round(lifetime_energy(
            args.area, args.efficiency, args.irradiance, args.pr, args.lifetime
        ), 2)
        result["specific_yield_kwh_kw"] = round(specific_yield(kwh, args.area * args.efficiency * 1000 / 1000), 2)

        if args.format == "json":
            print(json.dumps(result, indent=2))
        else:
            print("\n=== Solar Energy Calculation Results ===\n")
            print(f"Annual Energy Production:  {result['annual_energy_kwh']:,.2f} kWh")
            if args.rated_power:
                print(f"Capacity Factor:           {result['capacity_factor']:.1%}")
            print(f"Lifetime Energy ({args.lifetime} years): {result['lifetime_energy_kwh']:,.2f} kWh")
            print(f"Specific Yield:            {result['specific_yield_kwh_kw']:,.2f} kWh/kW")
            print("\nParameters:")
            for key, value in result["parameters"].items():
                print(f"  {key}: {value}")

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_financial(args: argparse.Namespace) -> int:
    """Execute financial analysis."""
    try:
        roi_result = calculate_roi(
            args.investment,
            args.annual_energy,
            args.rate,
            args.lifetime,
            args.discount_rate,
            args.om_cost,
        )

        lcoe = calculate_lcoe(
            args.investment,
            args.annual_energy,
            args.lifetime,
            args.discount_rate,
            args.om_cost,
        )

        payback = calculate_payback_period(
            args.investment,
            args.annual_energy,
            args.rate,
            args.om_cost,
        )

        result = {
            "roi_percent": round(roi_result.roi * 100, 2),
            "net_profit": round(roi_result.profit, 2),
            "lcoe_per_kwh": round(lcoe, 4),
            "payback_years": round(payback, 2),
            "npv": round(roi_result.net_present_value, 2),
            "total_savings": round(roi_result.total_savings, 2),
            "parameters": {
                "investment": args.investment,
                "annual_energy_kwh": args.annual_energy,
                "electricity_rate": args.rate,
                "lifetime_years": args.lifetime,
                "discount_rate": args.discount_rate,
                "om_cost_per_kwh": args.om_cost,
            }
        }

        if args.format == "json":
            print(json.dumps(result, indent=2))
        else:
            print("\n=== Financial Analysis Results ===\n")
            print(f"Return on Investment (ROI):  {result['roi_percent']:.1f}%")
            print(f"Net Profit:                  ${result['net_profit']:,.2f}")
            print(f"Levelized Cost of Energy:    ${result['lcoe_per_kwh']:.4f}/kWh")
            print(f"Payback Period:              {result['payback_years']:.1f} years")
            print(f"Net Present Value:           ${result['npv']:,.2f}")
            print(f"Total Lifetime Savings:      ${result['total_savings']:,.2f}")
            print("\nParameters:")
            for key, value in result["parameters"].items():
                print(f"  {key}: {value}")

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_panels(args: argparse.Namespace) -> int:
    """Execute panel database operations."""
    try:
        if args.list:
            panels = list_available_panels()
            print("\n=== Available Panel Types ===\n")
            print(f"{'Panel ID':<20} {'Technology':<15} {'Efficiency':<12} {'Cost/W':<10}")
            print("-" * 60)
            for panel in panels:
                panel_id = panel.get('id', 'unknown')
                technology = panel.get('technology', 'N/A')
                if hasattr(technology, 'value'):
                    technology = technology.value
                efficiency = panel.get('efficiency', 0)
                cost = panel.get('cost_per_watt', 0)
                print(f"{panel_id:<20} {technology:<15} {efficiency:>8.1%}    ${cost:.2f}")
            print(f"\nTotal: {len(panels)} panel types available")
            return 0

        if args.panel:
            try:
                specs = get_panel_specs(args.panel)
                print(f"\n=== Panel Specifications: {specs.name} ===\n")
                print(f"Technology:     {specs.technology.value}")
                print(f"Efficiency:     {specs.efficiency:.1%}")
                print(f"Cost per Watt:  ${specs.cost_per_watt:.2f}/W")
                print(f"Temperature Coefficient: {specs.temp_coefficient:.2f}%/°C")
                print(f"Lifetime:       {specs.lifetime_years} years")
                print(f"Degradation Rate: {specs.degradation_rate:.2%}/year")
                if specs.warranty_years:
                    print(f"Warranty:       {specs.warranty_years} years")
                if specs.description:
                    print(f"\nDescription:    {specs.description}")
                return 0
            except ValueError as e:
                print(f"Error: {e}", file=sys.stderr)
                return 1

        print("Please specify --list or --panel <panel_id>")
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_report(args: argparse.Namespace) -> int:
    """Generate comprehensive report."""
    try:
        # Get panel specifications
        panel_specs = get_panel_specs(args.panel)
        
        # Calculate rated power
        rated_power_kw = args.area * panel_specs.efficiency * 1.0  # kW
        
        # Calculate annual energy
        annual_kwh = annual_energy(
            args.area,
            panel_specs.efficiency,
            args.irradiance,
            DEFAULT_CONFIG.performance_ratio,
        )

        # Create report
        from datetime import datetime
        report = YieldReport(
            timestamp=datetime.now().isoformat(),
            location="Standard Test Conditions",
            system_capacity_kw=rated_power_kw,
            panel_area_m2=args.area,
            annual_energy_kwh=annual_kwh,
            monthly_energy_kwh=None,
            lifetime_energy_kwh=lifetime_energy(
                args.area, panel_specs.efficiency, args.irradiance, 
                DEFAULT_CONFIG.performance_ratio, panel_specs.lifespan_years
            ),
            capacity_factor=capacity_factor(annual_kwh, rated_power_kw),
            financial_summary=None,
            panel_info={
                "type": args.panel,
                "efficiency": panel_specs.efficiency,
                "technology": panel_specs.technology.value,
                "cost_per_watt": panel_specs.cost_per_watt,
            },
            assumptions={
                "performance_ratio": DEFAULT_CONFIG.performance_ratio,
                "annual_irradiance": args.irradiance,
                "degradation_rate": panel_specs.degradation_rate,
            },
        )

        # Export report
        if args.format == "json":
            export_to_json(report, args.output)
        else:
            export_to_csv(report, args.output)

        print(f"Report successfully generated: {args.output}")
        print(f"\nSummary:")
        print(f"  System Size:      {rated_power_kw:.2f} kW")
        print(f"  Annual Energy:    {annual_kwh:,.0f} kWh")
        print(f"  Panel Type:       {panel_specs.name}")
        print(f"  Investment:       ${args.investment:,.2f}")
        
        # Calculate financial metrics for display
        roi_result = calculate_roi(args.investment, annual_kwh, args.rate, panel_specs.lifespan_years)
        lcoe_val = calculate_lcoe(args.investment, annual_kwh, panel_specs.lifespan_years)
        payback_val = calculate_payback_period(args.investment, annual_kwh, args.rate)
        
        print(f"  LCOE:             ${lcoe_val:.4f}/kWh")
        print(f"  ROI:              {roi_result.roi:.1%}")
        print(f"  Payback Period:   {payback_val:.1f} years")

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def main(argv: Optional[list[str]] = None) -> int:
    """Main entry point for CLI."""
    args = parse_args()

    if args.command is None:
        print("Use --help to see available commands")
        return 1

    if args.command == "calculate":
        return cmd_calculate(args)
    elif args.command == "financial":
        return cmd_financial(args)
    elif args.command == "panels":
        return cmd_panels(args)
    elif args.command == "report":
        return cmd_report(args)
    else:
        print(f"Unknown command: {args.command}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
