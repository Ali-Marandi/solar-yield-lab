Solar Yield Lab Documentation
==============================

**Solar Yield Lab** is a comprehensive, dependency-free Python library for photovoltaic (PV) energy yield calculations and financial analysis.

.. toctree::
   :maxdepth: 2
   :caption: Contents:

   introduction
   installation
   quickstart
   api/modules
   examples
   contributing
   changelog

Features
--------

* **Energy Calculations**: Annual, monthly, and daily energy yield estimates
* **Financial Analysis**: ROI, LCOE, payback period, and NPV calculations
* **Panel Database**: Pre-configured solar panel types with custom panel support
* **Data Export**: JSON and CSV report generation
* **CLI Interface**: Command-line tool for quick calculations
* **Zero Dependencies**: Pure Python implementation

Quick Example
-------------

.. code-block:: python

   from solar_yield_lib import calculate_annual_energy, calculate_roi
   
   # Calculate annual energy production
   annual_energy = calculate_annual_energy(
       area_m2=10,
       efficiency=0.20,
       irradiance_kwh_m2=1800
   )
   print(f"Annual Energy: {annual_energy:.2f} kWh")
   
   # Calculate financial metrics
   roi = calculate_roi(
       investment=5000,
       annual_energy_kwh=annual_energy,
       electricity_rate=0.12
   )
   print(f"ROI: {roi:.1f}%")

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
