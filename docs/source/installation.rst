Installation
============

Solar Yield Lab can be installed from PyPI or from source.

From PyPI (Recommended)
-----------------------

Install the latest stable release using pip:

.. code-block:: bash

   pip install solar-yield-lab

Optional Dependencies
---------------------

For development and documentation building, install with optional dependencies:

.. code-block:: bash

   # Development tools
   pip install solar-yield-lab[dev]
   
   # Documentation tools
   pip install solar-yield-lab[docs]
   
   # All optional dependencies
   pip install solar-yield-lab[dev,docs]

Development Tools Include:
~~~~~~~~~~~~~~~~~~~~~~~~~~

* pytest - Testing framework
* pytest-cov - Coverage reporting
* black - Code formatting
* ruff - Linting
* mypy - Type checking
* pre-commit - Git hooks

Documentation Tools Include:
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* sphinx - Documentation generator
* sphinx-rtd-theme - ReadTheDocs theme
* sphinx-autodoc-typehints - Type hints in docs
* numpydoc - NumPy-style docstrings

From Source
-----------

Clone the repository and install in editable mode:

.. code-block:: bash

   git clone https://github.com/solar-yield-lab/solar-yield.git
   cd solar-yield
   pip install -e .
   
   # With development dependencies
   pip install -e ".[dev,docs]"

Verify Installation
-------------------

Test your installation by running:

.. code-block:: bash

   # Check CLI is available
   solar-yield --version
   
   # Run tests
   python -m pytest test_solar_yield_lib.py
   
   # Try a quick calculation
   solar-yield calculate --area 10 --efficiency 0.20 --irradiance 1800

Python Version Support
----------------------

Solar Yield Lab supports Python 3.10, 3.11, 3.12, and 3.13.

System Requirements
-------------------

* Python >= 3.10
* No external dependencies required (pure Python standard library)
