csvclean Documentation
======================

A powerful CSV data cleaning tool with validation and summarization capabilities.

Features
--------

- **Clean**: Remove duplicates, fill missing values, and infer data types automatically
- **Validate**: Validate CSV data against YAML Schema definitions
- **Summarize**: Generate comprehensive field statistics with HTML output

Installation
------------

.. code-block:: bash

   pip install csvclean

Quick Start
-----------

Clean a CSV file:

.. code-block:: bash

   csvclean clean input.csv -o output.csv

Validate with YAML Schema:

.. code-block:: bash

   csvclean validate input.csv --schema schema.yaml

Generate HTML summary:

.. code-block:: bash

   csvclean summarize input.csv -o report.html

Contents
--------

.. toctree::
   :maxdepth: 2
   :caption: User Guide

   installation
   usage
   examples

.. toctree::
   :maxdepth: 2
   :caption: API Reference

   api/csvclean
   api/csvclean.cleaner
   api/csvclean.validator
   api/csvclean.summarizer
   api/csvclean.utils
   api/csvclean.exceptions

.. toctree::
   :maxdepth: 1
   :caption: Development

   development
   changelog

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
