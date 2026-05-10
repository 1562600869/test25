Development
===========

Setting Up Development Environment
----------------------------------

.. code-block:: bash

   git clone https://github.com/example/csvclean.git
   cd csvclean
   python -m venv .venv
   source .venv/bin/activate
   pip install -e ".[dev]"

Running Tests
-------------

Run all tests:

.. code-block:: bash

   pytest

Run tests with coverage report:

.. code-block:: bash

   pytest --cov=csvclean --cov-report=html

Type Checking
-------------

.. code-block:: bash

   mypy --strict csvclean

Linting
-------

.. code-block:: bash

   ruff check csvclean tests

Building Documentation
----------------------

.. code-block:: bash

   cd docs
   make html

Version Management
------------------

Use bump2version to manage versions:

.. code-block:: bash

   bump2version patch  # 0.1.0 -> 0.1.1
   bump2version minor  # 0.1.0 -> 0.2.0
   bump2version major  # 0.1.0 -> 1.0.0

Building Distribution
---------------------

.. code-block:: bash

   python -m build

Publishing to PyPI
------------------

.. code-block:: bash

   twine upload dist/*
