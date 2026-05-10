"""Tests for DataValidator class."""

from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from csvclean.exceptions import SchemaError, ValidationError
from csvclean.validator import DataValidator


class TestDataValidator:
    """Tests for DataValidator functionality."""

    def test_init(self) -> None:
        """Test DataValidator initialization."""
        validator = DataValidator()
        assert validator.schema is None
        assert validator.validator is None
        assert validator.validation_errors == []

    def test_load_schema_from_file(self, valid_schema_file: Path) -> None:
        """Test loading schema from YAML file."""
        validator = DataValidator()
        validator.load_schema(str(valid_schema_file))

        assert validator.schema is not None
        assert validator.validator is not None

    def test_load_schema_from_dict(self, valid_schema_dict: dict[str, Any]) -> None:
        """Test loading schema from dictionary."""
        validator = DataValidator()
        validator.load_schema_from_dict(valid_schema_dict)

        assert validator.schema is not None
        assert validator.validator is not None

    def test_load_schema_nonexistent_file(self) -> None:
        """Test loading schema from nonexistent file."""
        validator = DataValidator()
        with pytest.raises(SchemaError):
            validator.load_schema("/nonexistent/path/schema.yaml")

    def test_load_schema_empty_file(self, tmp_path: Path) -> None:
        """Test loading schema from empty file."""
        empty_file = tmp_path / "empty.yaml"
        empty_file.write_text("")

        validator = DataValidator()
        with pytest.raises(SchemaError):
            validator.load_schema(str(empty_file))

    def test_load_schema_invalid_yaml(self, tmp_path: Path) -> None:
        """Test loading schema from invalid YAML file."""
        invalid_file = tmp_path / "invalid.yaml"
        invalid_file.write_text("invalid: yaml: [content: :")

        validator = DataValidator()
        with pytest.raises(SchemaError):
            validator.load_schema(str(invalid_file))

    def test_load_schema_invalid_dict(self) -> None:
        """Test loading invalid schema dict."""
        validator = DataValidator()
        invalid_schema = {
            "type": "object",
            "properties": {
                "field": {"type": "string", "minLength": "not_a_number"}
            }
        }
        with pytest.raises(SchemaError):
            validator.load_schema_from_dict(invalid_schema)

    def test_validate_dataframe_valid(
        self,
        dataframe_matching_schema: pd.DataFrame,
        valid_schema_dict: dict[str, Any],
    ) -> None:
        """Test validating a valid DataFrame."""
        validator = DataValidator()
        validator.load_schema_from_dict(valid_schema_dict)
        result = validator.validate_dataframe(dataframe_matching_schema)

        assert result["valid"] is True
        assert result["error_count"] == 0

    def test_validate_dataframe_invalid(
        self,
        dataframe_violating_schema: pd.DataFrame,
        valid_schema_dict: dict[str, Any],
    ) -> None:
        """Test validating an invalid DataFrame."""
        validator = DataValidator()
        validator.load_schema_from_dict(valid_schema_dict)
        result = validator.validate_dataframe(dataframe_violating_schema)

        assert result["valid"] is False
        assert result["error_count"] > 0

    def test_validate_dataframe_no_schema_loaded(
        self, sample_dataframe: pd.DataFrame
    ) -> None:
        """Test validating without loading schema."""
        validator = DataValidator()
        with pytest.raises(SchemaError):
            validator.validate_dataframe(sample_dataframe)

    def test_validate_dataframe_fail_fast(
        self,
        dataframe_violating_schema: pd.DataFrame,
        valid_schema_dict: dict[str, Any],
    ) -> None:
        """Test fail fast validation."""
        validator = DataValidator()
        validator.load_schema_from_dict(valid_schema_dict)

        with pytest.raises(ValidationError):
            validator.validate_dataframe(dataframe_violating_schema, fail_fast=True)

    def test_validate_required_columns_present(
        self,
        dataframe_matching_schema: pd.DataFrame,
        valid_schema_dict: dict[str, Any],
    ) -> None:
        """Test validating required columns when all present."""
        validator = DataValidator()
        validator.load_schema_from_dict(valid_schema_dict)
        result = validator.validate_required_columns(dataframe_matching_schema)

        assert result["valid"] is True
        assert result["missing_columns"] == []

    def test_validate_required_columns_missing(
        self, valid_schema_dict: dict[str, Any]
    ) -> None:
        """Test validating required columns when some missing."""
        validator = DataValidator()
        validator.load_schema_from_dict(valid_schema_dict)

        df_missing = pd.DataFrame({"id": [1, 2, 3], "name": ["a", "b", "c"]})
        result = validator.validate_required_columns(df_missing)

        assert result["valid"] is False
        assert "age" in result["missing_columns"]

    def test_validate_required_columns_no_schema(self) -> None:
        """Test required column validation without schema."""
        validator = DataValidator()
        with pytest.raises(SchemaError):
            validator.validate_required_columns(pd.DataFrame())

    def test_validate_column_types_correct(
        self,
        dataframe_matching_schema: pd.DataFrame,
        valid_schema_dict: dict[str, Any],
    ) -> None:
        """Test column type validation with correct types."""
        validator = DataValidator()
        validator.load_schema_from_dict(valid_schema_dict)
        result = validator.validate_column_types(dataframe_matching_schema)

        assert result["valid"] is True

    def test_validate_column_types_no_schema(self) -> None:
        """Test column type validation without schema."""
        validator = DataValidator()
        with pytest.raises(SchemaError):
            validator.validate_column_types(pd.DataFrame())

    def test_get_validation_errors(
        self,
        dataframe_violating_schema: pd.DataFrame,
        valid_schema_dict: dict[str, Any],
    ) -> None:
        """Test getting validation errors."""
        validator = DataValidator()
        validator.load_schema_from_dict(valid_schema_dict)
        validator.validate_dataframe(dataframe_violating_schema)

        errors = validator.get_validation_errors()
        assert len(errors) > 0

    def test_validate_complete(
        self,
        dataframe_matching_schema: pd.DataFrame,
        valid_schema_file: Path,
    ) -> None:
        """Test complete validation with schema file."""
        validator = DataValidator()
        result = validator.validate(dataframe_matching_schema, schema_path=str(valid_schema_file))

        assert result["valid"] is True

    def test_validate_no_schema_path(
        self,
        dataframe_matching_schema: pd.DataFrame,
        valid_schema_dict: dict[str, Any],
    ) -> None:
        """Test complete validation without schema path (pre-loaded)."""
        validator = DataValidator()
        validator.load_schema_from_dict(valid_schema_dict)
        result = validator.validate(dataframe_matching_schema)

        assert result["valid"] is True
