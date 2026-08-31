Quick Start Guide
=================

This guide will help you get started with Solar Yield Lab in just a few minutes.

Basic Energy Calculation
------------------------

Calculate annual energy production for a solar PV system:

.. code-block:: python

   from solar_yield_lib import calculate_annual_energy
   
   # Basic calculation
   energy = calculate_annual_energy(
       area_m2=10,           # Panel area in square meters
       efficiency=0.20,      # Panel efficiency (20%)
       irradiance_kwh_m2=1800  # Annual solar irradiance
   )
   
   print(f"Annual Energy: {energy:.2f} kWh")
   # Output: Annual Energy: 2880.00 kWh

Advanced Energy Calculations
----------------------------

Monthly and lifetime projections:

.. code-block:: python

   from solar_yield_lib import (
       calculate_monthly_energy,
       calculate_lifetime_energy,
       calculate_capacity_factor
   )
   
   # Monthly breakdown
   monthly = calculate_monthly_energy(
       area_m2=10,
       efficiency=0.20,
       irradiance_kwh_m2=1800
   )
   
   for month, energy in enumerate(monthly, 1):
       print(f"Month {month}: {energy:.2f} kWh")
   
   # Lifetime energy (25 years with degradation)
   lifetime = calculate_lifetime_energy(
       area_m2=10,
       efficiency=0.20,
       irradiance_kwh_m2=1800,
       lifetime_years=25
   )
   print(f"Lifetime Energy: {lifetime:.2f} kWh")
   
   # Capacity factor
   cf = calculate_capacity_factor(
       area_m2=10,
       efficiency=0.20,
       irradiance_kwh_m2=1800
   )
   print(f"Capacity Factor: {cf:.2%}")

Financial Analysis
------------------

Evaluate the financial viability of your solar investment:

.. code-block:: python

   from solar_yield_lib import (
       calculate_roi,
       calculate_lcoe,
       calculate_payback_period,
       calculate_npv
   )
   
   investment = 5000  # USD
   annual_energy = 3000  # kWh
   electricity_rate = 0.12  # USD/kWh
   
   # Return on Investment
   roi = calculate_roi(investment, annual_energy, electricity_rate)
   print(f"ROI: {roi:.1f}%")
   
   # Levelized Cost of Energy
   lcoe = calculate_lcoe(investment, annual_energy)
   print(f"LCOE: ${lcoe:.4f}/kWh")
   
   # Payback Period
   payback = calculate_payback_period(investment, annual_energy, electricity_rate)
   print(f"Payback: {payback:.1f} years")
   
   # Net Present Value
   npv = calculate_npv(investment, annual_energy, electricity_rate)
   print(f"NPV: ${npv:.2f}")

Working with Solar Panels
-------------------------

Use pre-configured panel types or create custom panels:

.. code-block:: python

   from solar_yield_lib import get_panel, create_custom_panel, list_panels
   
   # List available panels
   panels = list_panels()
   print("Available panels:", panels)
   
   # Get premium monocrystalline panel
   panel = get_panel('mono_premium')
   print(f"Efficiency: {panel.efficiency:.2%}")
   print(f"Cost: ${panel.cost_per_watt:.2f}/W")
   
   # Create custom panel
   custom = create_custom_panel(
       name='my_custom_panel',
       efficiency=0.22,
       cost_per_watt=0.55,
       technology='monocrystalline'
   )

Generating Reports
------------------

Create comprehensive JSON or CSV reports:

.. code-block:: python

   from solar_yield_lib import generate_json_report, generate_csv_report
   
   # JSON report
   json_data = generate_json_report(
       area_m2=10,
       efficiency=0.20,
       irradiance_kwh_m2=1800,
       investment=5000,
       electricity_rate=0.12
   )
   
   # Save to file
   import json
   with open('solar_report.json', 'w') as f:
       json.dump(json_data, f, indent=2)
   
   # CSV report
   csv_data = generate_csv_report(
       area_m2=10,
       panel_type='mono_premium',
       investment=5000
   )
   print(csv_data)

Command-Line Usage
------------------

Quick calculations without writing code:

.. code-block:: bash

   # Energy calculation
   solar-yield calculate --area 10 --efficiency 0.20 --irradiance 1800
   
   # Financial analysis
   solar-yield financial --investment 5000 --annual-energy 3000 --rate 0.12
   
   # List panels
   solar-yield panels --list
   
   # Get panel specs
   solar-yield panels --panel mono_premium
   
   # Comprehensive report
   solar-yield report --area 10 --panel mono_premium --investment 5000 --output report.json

Next Steps
----------

* Explore the :doc:`api/modules` for complete API reference
* Check out :doc:`examples` for more advanced use cases
* Read :doc:`introduction` to learn about all features
