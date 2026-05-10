"""Pytest configuration and fixtures for csvclean tests."""

from pathlib import Path
from typing import Any

import pandas as pd
import pytest
import yaml


@pytest.fixture
def sample_dataframe() -> pd.DataFrame:
    """Create a sample DataFrame for testing."""
    return pd.DataFrame(
        {
            "id": [1, 2, 3, 4, 5],
            "name": ["Alice", "Bob", "Charlie", "David", "Eve"],
            "age": [25, 30, 35, 40, 45],
            "score": [90.5, 85.0, None, 92.0, 88.5],
            "is_active": [True, True, False, True, False],
        }
    )


@pytest.fixture
def dataframe_with_duplicates() -> pd.DataFrame:
    """Create a DataFrame with duplicate rows."""
    return pd.DataFrame(
        {
            "id": [1, 2, 2, 3, 3, 3],
            "name": ["Alice", "Bob", "Bob", "Charlie", "Charlie", "Charlie"],
            "value": [10, 20, 20, 30, 30, 30],
        }
    )


@pytest.fixture
def dataframe_with_missing() -> pd.DataFrame:
    """Create a DataFrame with missing values."""
    return pd.DataFrame(
        {
            "numeric": [1, 2, None, 4, 5],
            "text": ["a", None, "c", "d", None],
            "numeric_with_mode": [1, 2, 2, 2, None],
        }
    )


@pytest.fixture
def dataframe_for_type_inference() -> pd.DataFrame:
    """Create a DataFrame for type inference testing."""
    return pd.DataFrame(
        {
            "numeric_str": ["1", "2", "3", "4", "5"],
            "datetime_str": ["2023-01-01", "2023-01-02", "2023-01-03", "2023-01-04", "2023-01-05"],
            "bool_str": ["true", "false", "True", "False", "yes"],
            "already_numeric": [1, 2, 3, 4, 5],
        }
    )


@pytest.fixture
def test_csv_dir(tmp_path: Path) -> Path:
    """Create a temporary directory with test CSV files."""
    csv_dir = tmp_path / "csv_files"
    csv_dir.mkdir()

    sample_csv = csv_dir / "sample.csv"
    sample_csv.write_text("id,name,age,score,is_active\n1,Alice,25,90.5,True\n2,Bob,30,85.0,True\n3,Charlie,35,,False\n")

    return csv_dir


@pytest.fixture
def valid_schema_dict() -> dict[str, Any]:
    """Create a valid JSON schema as dictionary."""
    return {
        "type": "object",
        "properties": {
            "id": {"type": "integer", "minimum": 1},
            "name": {"type": "string", "minLength": 1},
            "age": {"type": "integer", "minimum": 0, "maximum": 150},
            "score": {"type": ["number", "null"], "minimum": 0, "maximum": 100},
            "is_active": {"type": "boolean"},
        },
        "required": ["id", "name", "age"],
    }


@pytest.fixture
def valid_schema_file(tmp_path: Path, valid_schema_dict: dict[str, Any]) -> Path:
    """Create a temporary YAML schema file."""
    schema_file = tmp_path / "schema.yaml"
    with open(schema_file, "w", encoding="utf-8") as f:
        yaml.dump(valid_schema_dict, f)
    return schema_file


@pytest.fixture
def dataframe_matching_schema() -> pd.DataFrame:
    """Create a DataFrame that matches the valid schema."""
    return pd.DataFrame(
        {
            "id": [1, 2, 3],
            "name": ["Alice", "Bob", "Charlie"],
            "age": [25, 30, 35],
            "score": [90.5, 85.0, 95.0],
            "is_active": [True, True, False],
        }
    )


@pytest.fixture
def dataframe_violating_schema() -> pd.DataFrame:
    """Create a DataFrame that violates the valid schema."""
    return pd.DataFrame(
        {
            "id": [-1, 2, 3],
            "name": ["Alice", "", "Charlie"],
            "age": [25, 200, 35],
            "score": [90.5, 85.0, 95.0],
            "is_active": [True, True, False],
        }
    )
