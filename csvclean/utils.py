"""Utility functions for csvclean."""

from pathlib import Path
from typing import Any

import pandas as pd

from csvclean.exceptions import CSVReadError, CSVWriteError


def read_csv(file_path: str, **kwargs: Any) -> pd.DataFrame:
    """
    Read a CSV file into a pandas DataFrame.

    Args:
        file_path: Path to the CSV file.
        **kwargs: Additional keyword arguments passed to pandas.read_csv.

    Returns:
        DataFrame containing the CSV data.

    Raises:
        CSVReadError: If there's an error reading the file.
    """
    try:
        return pd.read_csv(file_path, **kwargs)
    except Exception as exc:
        raise CSVReadError(f"Failed to read CSV file: {file_path}") from exc


def write_csv(data_frame: pd.DataFrame, file_path: str, **kwargs: Any) -> None:
    """
    Write a pandas DataFrame to a CSV file.

    Args:
        data_frame: DataFrame to write.
        file_path: Path where the CSV file should be saved.
        **kwargs: Additional keyword arguments passed to pandas.to_csv.

    Raises:
        CSVWriteError: If there's an error writing the file.
    """
    try:
        output_path = Path(file_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        data_frame.to_csv(file_path, index=False, **kwargs)
    except Exception as exc:
        raise CSVWriteError(f"Failed to write CSV file: {file_path}") from exc


def ensure_directory(file_path: str) -> None:
    """
    Ensure the directory for a file exists.

    Args:
        file_path: Path to the file.
    """
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)


def get_file_extension(file_path: str) -> str:
    """
    Get the file extension of a file.

    Args:
        file_path: Path to the file.

    Returns:
        The file extension (lowercase, without the dot).
    """
    return Path(file_path).suffix.lower().lstrip(".")


def get_dataframe_info(data_frame: pd.DataFrame) -> dict[str, Any]:
    """
    Get basic information about a DataFrame.

    Args:
        data_frame: The DataFrame to inspect.

    Returns:
        Dictionary containing DataFrame information.
    """
    return {
        "rows": len(data_frame),
        "columns": len(data_frame.columns),
        "column_names": list(data_frame.columns),
        "dtypes": {col: str(dtype) for col, dtype in data_frame.dtypes.items()},
        "memory_usage": data_frame.memory_usage(deep=True).sum(),
    }
