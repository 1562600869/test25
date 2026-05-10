"""Data validation functionality for csvclean using YAML Schema."""

from typing import Any

import pandas as pd
import yaml
from jsonschema import Draft7Validator
from jsonschema import SchemaError as JSONSchemaError

from csvclean.exceptions import SchemaError, ValidationError


class DataValidator:
    """
    A class for validating CSV data against YAML Schema definitions.

    This class reads YAML schema files and validates DataFrame rows
    against the defined schema.
    """

    def __init__(self) -> None:
        """Initialize the DataValidator."""
        self.schema: dict[str, Any] | None = None
        self.validator: Draft7Validator | None = None
        self.validation_errors: list[dict[str, Any]] = []

    def load_schema(self, schema_path: str) -> None:
        """
        Load a YAML schema from a file.

        Args:
            schema_path: Path to the YAML schema file.

        Raises:
            SchemaError: If the schema file cannot be read or is invalid.
        """
        try:
            with open(schema_path, encoding="utf-8") as f:
                self.schema = yaml.safe_load(f)

            if self.schema is None:
                raise SchemaError("Schema file is empty")

            Draft7Validator.check_schema(self.schema)
            self.validator = Draft7Validator(self.schema)
        except yaml.YAMLError as exc:
            raise SchemaError(f"Failed to parse YAML schema: {exc}") from exc
        except JSONSchemaError as exc:
            raise SchemaError(f"Invalid JSON Schema: {exc}") from exc
        except FileNotFoundError as exc:
            raise SchemaError(f"Schema file not found: {schema_path}") from exc
        except Exception as exc:
            raise SchemaError(f"Failed to load schema: {exc}") from exc

    def load_schema_from_dict(self, schema_dict: dict[str, Any]) -> None:
        """
        Load a schema from a dictionary.

        Args:
            schema_dict: The schema as a dictionary.

        Raises:
            SchemaError: If the schema is invalid.
        """
        try:
            Draft7Validator.check_schema(schema_dict)
            self.schema = schema_dict
            self.validator = Draft7Validator(self.schema)
        except JSONSchemaError as exc:
            raise SchemaError(f"Invalid JSON Schema: {exc}") from exc

    def validate_dataframe(
        self, data_frame: pd.DataFrame, fail_fast: bool = False
    ) -> dict[str, Any]:
        """
        Validate an entire DataFrame against the loaded schema.

        Args:
            data_frame: The DataFrame to validate.
            fail_fast: If True, stop at the first validation error.

        Returns:
            Dictionary containing validation results:
            - 'valid': Boolean indicating if validation passed
            - 'error_count': Number of validation errors
            - 'errors': List of validation errors

        Raises:
            SchemaError: If no schema is loaded.
            ValidationError: If validation fails and fail_fast is True.
        """
        if self.validator is None or self.schema is None:
            raise SchemaError("No schema loaded. Call load_schema() first.")

        self.validation_errors = []
        total_rows = len(data_frame)

        for idx, row in data_frame.iterrows():
            row_dict = row.to_dict()
            row_errors = self._validate_row(row_dict, idx)

            for error in row_errors:
                self.validation_errors.append(error)
                if fail_fast:
                    raise ValidationError(
                        f"Validation failed at row {idx}: {error['message']}"
                    )

        is_valid = len(self.validation_errors) == 0

        return {
            "valid": is_valid,
            "total_rows": total_rows,
            "error_count": len(self.validation_errors),
            "errors": self.validation_errors,
        }

    def _validate_row(self, row_dict: dict[str, Any], row_index: int) -> list[dict[str, Any]]:
        """Validate a single row against the schema."""
        errors: list[dict[str, Any]] = []

        if self.validator is None:
            return errors

        for error in self.validator.iter_errors(row_dict):
            errors.append(
                {
                    "row": row_index,
                    "path": list(error.path),
                    "message": error.message,
                    "schema_path": list(error.schema_path),
                }
            )

        return errors

    def validate_column_types(self, data_frame: pd.DataFrame) -> dict[str, Any]:
        """
        Validate column types based on schema properties.

        Args:
            data_frame: The DataFrame to validate.

        Returns:
            Dictionary containing column type validation results.

        Raises:
            SchemaError: If no schema is loaded.
        """
        if self.schema is None:
            raise SchemaError("No schema loaded. Call load_schema() first.")

        properties = self.schema.get("properties", {})
        results: dict[str, Any] = {"columns": {}}
        all_valid = True

        for col_name, col_schema in properties.items():
            expected_type = col_schema.get("type", "string")
            col_result = self._check_column_type(data_frame, col_name, expected_type)
            results["columns"][col_name] = col_result
            if not col_result["valid"]:
                all_valid = False

        results["valid"] = all_valid
        return results

    def _check_column_type(
        self, data_frame: pd.DataFrame, column_name: str, expected_type: str | list[str]
    ) -> dict[str, Any]:
        """Check if a column's values match the expected type."""
        if column_name not in data_frame.columns:
            return {
                "valid": False,
                "error": f"Column '{column_name}' not found in DataFrame",
            }

        series = data_frame[column_name]
        actual_dtype = str(series.dtype)

        type_mapping: dict[str, list[str]] = {
            "string": ["object", "string", "str"],
            "number": ["float64", "float32", "float16"],
            "integer": ["int64", "int32", "int16", "int8", "uint64", "uint32", "uint16", "uint8"],
            "boolean": ["bool"],
            "array": ["object"],
            "object": ["object"],
            "null": ["float64", "object"],
        }

        expected_types = expected_type if isinstance(expected_type, list) else [expected_type]

        is_valid = False
        for etype in expected_types:
            valid_types = type_mapping.get(etype, [actual_dtype])
            if any(t in actual_dtype for t in valid_types):
                is_valid = True
                break

        return {
            "valid": is_valid,
            "expected_type": expected_type,
            "actual_dtype": actual_dtype,
        }

    def validate_required_columns(self, data_frame: pd.DataFrame) -> dict[str, Any]:
        """
        Validate that all required columns are present.

        Args:
            data_frame: The DataFrame to validate.

        Returns:
            Dictionary containing required column validation results.

        Raises:
            SchemaError: If no schema is loaded.
        """
        if self.schema is None:
            raise SchemaError("No schema loaded. Call load_schema() first.")

        required = self.schema.get("required", [])
        missing = [col for col in required if col not in data_frame.columns]
        present = [col for col in required if col in data_frame.columns]

        return {
            "valid": len(missing) == 0,
            "required_columns": required,
            "missing_columns": missing,
            "present_columns": present,
        }

    def get_validation_errors(self) -> list[dict[str, Any]]:
        """Get all validation errors from the last validation."""
        return list(self.validation_errors)

    def validate(
        self, data_frame: pd.DataFrame, schema_path: str | None = None
    ) -> dict[str, Any]:
        """
        Complete validation including columns and rows.

        Args:
            data_frame: The DataFrame to validate.
            schema_path: Optional path to schema file (will be loaded if provided).

        Returns:
            Dictionary with complete validation results.
        """
        if schema_path is not None:
            self.load_schema(schema_path)

        required_check = self.validate_required_columns(data_frame)
        type_check = self.validate_column_types(data_frame)
        row_check = self.validate_dataframe(data_frame)

        return {
            "valid": required_check["valid"] and type_check["valid"] and row_check["valid"],
            "required_columns": required_check,
            "column_types": type_check,
            "rows": row_check,
        }
