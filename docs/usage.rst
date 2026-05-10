Usage
=====

Command Line Interface
----------------------

csvclean provides three main commands:

Clean Command
~~~~~~~~~~~~~

The ``clean`` command removes duplicates, fills missing values, and infers data types.

.. code-block:: bash

   csvclean clean input.csv -o output.csv

Options:

- ``-o, --output``: Output CSV file path (required)
- ``--no-dedup``: Skip duplicate removal
- ``--no-fill``: Skip missing value filling
- ``--no-infer``: Skip type inference
- ``--fill-strategy``: Strategy for filling missing values (mean, median, mode, ffill, bfill)
- ``--json-stats``: Save cleaning statistics to a JSON file
- ``-v, --verbose``: Show verbose output

Validate Command
~~~~~~~~~~~~~~~~

The ``validate`` command validates CSV data against a YAML schema.

.. code-block:: bash

   csvclean validate input.csv --schema schema.yaml

Options:

- ``--schema``: YAML schema file path (required)
- ``--fail-fast``: Stop at first validation error
- ``--json-report``: Save validation report to a JSON file
- ``-v, --verbose``: Show detailed validation errors

Summarize Command
~~~~~~~~~~~~~~~~~

The ``summarize`` command generates field statistics and HTML summary.

.. code-block:: bash

   csvclean summarize input.csv -o report.html

Options:

- ``-o, --output``: Output HTML report path (required)
- ``--json-summary``: Save summary statistics to a JSON file
- ``-v, --verbose``: Show summary statistics

Schema Definition
-----------------

The validate command uses YAML schemas following JSON Schema format.

Example schema:

.. code-block:: yaml

   type: object
   properties:
     id:
       type: integer
       minimum: 1
     name:
       type: string
       minLength: 1
     age:
       type: integer
       minimum: 0
       maximum: 150
     score:
       type:
         - number
         - "null"
       minimum: 0
       maximum: 100
   required:
     - id
     - name
     - age
