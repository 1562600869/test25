Examples
========

Basic Data Cleaning
-------------------

.. code-block:: python

   import pandas as pd
   from csvclean.cleaner import DataCleaner

   df = pd.read_csv("input.csv")
   cleaner = DataCleaner()
   cleaned_df = cleaner.clean(df)

   print(cleaner.get_stats())
   cleaned_df.to_csv("output.csv", index=False)

Data Validation
---------------

.. code-block:: python

   import pandas as pd
   from csvclean.validator import DataValidator

   df = pd.read_csv("input.csv")
   validator = DataValidator()
   result = validator.validate(df, schema_path="schema.yaml")

   if result["valid"]:
       print("Validation passed!")
   else:
       print(f"Validation failed with {result['rows']['error_count']} errors")
       for error in result["rows"]["errors"]:
           print(f"Row {error['row']}: {error['message']}")

Data Summary
------------

.. code-block:: python

   import pandas as pd
   from csvclean.summarizer import DataSummarizer

   df = pd.read_csv("input.csv")
   summarizer = DataSummarizer()
   html_content = summarizer.generate_html_report(df, "report.html")

   summary = summarizer.get_summary()
   print(f"Rows: {summary['metadata']['row_count']}")
   print(f"Columns: {summary['metadata']['column_count']}")

Combined Workflow
-----------------

.. code-block:: python

   import pandas as pd
   from csvclean.cleaner import DataCleaner
   from csvclean.validator import DataValidator
   from csvclean.summarizer import DataSummarizer

   df = pd.read_csv("input.csv")

   cleaner = DataCleaner()
   cleaned_df = cleaner.clean(df)

   validator = DataValidator()
   validation = validator.validate(cleaned_df, schema_path="schema.yaml")

   if validation["valid"]:
       summarizer = DataSummarizer()
       summarizer.generate_html_report(cleaned_df, "summary.html")
       cleaned_df.to_csv("cleaned.csv", index=False)
   else:
       print("Validation failed")
