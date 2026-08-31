Introduction
============

Welcome to **Solar Yield Lab**, a comprehensive Python library for photovoltaic (PV) energy yield calculations and financial analysis.

Overview
--------

Solar Yield Lab provides accurate, transparent estimates of solar energy production and financial returns for PV systems. The library is designed to be:

* **Dependency-free**: No external libraries required beyond Python standard library
* **Transparent**: Clear calculations with documented assumptions
* **Comprehensive**: From basic energy yield to advanced financial metrics
* **Production-ready**: Fully tested and type-annotated

Key Features
------------

Energy Calculations
~~~~~~~~~~~~~~~~~~~

* Annual energy production estimates
* Monthly and daily breakdowns
* Lifetime energy projections (25+ years)
* Capacity factor and specific yield calculations
* Performance ratio adjustments

Financial Analysis
~~~~~~~~~~~~~~~~~~

* Return on Investment (ROI)
* Levelized Cost of Energy (LCOE)
* Payback period calculation
* Net Present Value (NPV)
* Internal Rate of Return (IRR)
* Lifetime savings projections

Panel Database
~~~~~~~~~~~~~~

* 7+ pre-configured panel types (Mono, Poly, Thin Film, PERC, HJT, Bifacial)
* Custom panel creation support
* Efficiency and cost data included

Data Export
~~~~~~~~~~~

* JSON report generation
* CSV export for spreadsheet analysis
* Comprehensive system reports

Command-Line Interface
~~~~~~~~~~~~~~~~~~~~~~

Quick calculations without writing code:

.. code-block:: bash

   solar-yield calculate --area 10 --efficiency 0.20 --irradiance 1800
   solar-yield financial --investment 5000 --annual-energy 3000 --rate 0.12
   solar-yield report --area 10 --panel mono_premium --investment 5000

Use Cases
---------

* Solar installers estimating system performance
* Financial analysts evaluating project viability
* Researchers studying renewable energy economics
* Homeowners planning rooftop solar installations
* Educators teaching sustainable energy concepts

License
-------

Solar Yield Lab is released under the MIT License. See the LICENSE file for details.
