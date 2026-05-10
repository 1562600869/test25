"""Tests for utils module."""

from pathlib import Path

import pandas as pd
import pytest

from csvclean.exceptions import CSVReadError, CSVWriteError
from csvclean.utils import (
    ensure_directory,
    get_dataframe_info,
    get_file_extension,
    read_csv,
    write_csv,
)


class TestUtils:
    """Tests for utility functions."""

    def test_read_csv_valid(self, test_csv_dir: Path) -> None:
        """Test reading a valid CSV file."""
        csv_file = test_csv_dir / "sample.csv"
        df = read_csv(str(csv_file))

        assert len(df) == 3
        assert list(df.columns) == ["id", "name", "age", "score", "is_active"]

    def test_read_csv_nonexistent(self) -> None:
        """Test reading a nonexistent CSV file."""
        with pytest.raises(CSVReadError):
            read_csv("/nonexistent/path/file.csv")

    def test_read_csv_invalid_content(self, tmp_path: Path) -> None:
        """Test reading an invalid CSV file."""
        invalid_file = tmp_path / "invalid.csv"
        invalid_file.write_text("this is not valid csv\na,b\nc,d,e")

        with pytest.raises(CSVReadError):
            read_csv(str(invalid_file))

    def test_write_csv(self, tmp_path: Path, sample_dataframe: pd.DataFrame) -> None:
        """Test writing a CSV file."""
        output_file = tmp_path / "output.csv"
        write_csv(sample_dataframe, str(output_file))

        assert output_file.exists()
        df_read = pd.read_csv(output_file)
        assert len(df_read) == 5

    def test_write_csv_creates_directory(
        self, tmp_path: Path, sample_dataframe: pd.DataFrame
    ) -> None:
        """Test that write_csv creates parent directories."""
        nested_output = tmp_path / "nested" / "path" / "output.csv"
        write_csv(sample_dataframe, str(nested_output))

        assert nested_output.exists()

    def test_write_csv_invalid_path(self, sample_dataframe: pd.DataFrame) -> None:
        """Test writing to an invalid path."""
        with pytest.raises(CSVWriteError):
            write_csv(sample_dataframe, "/nonexistent/dir/output.csv")

    def test_ensure_directory(self, tmp_path: Path) -> None:
        """Test ensuring directory exists."""
        dir_path = tmp_path / "new" / "nested" / "dir"
        file_path = dir_path / "test.txt"

        ensure_directory(str(file_path))

        assert dir_path.exists()

    def test_get_file_extension(self) -> None:
        """Test getting file extension."""
        assert get_file_extension("test.csv") == "csv"
        assert get_file_extension("test.CSV") == "csv"
        assert get_file_extension("path/to/test.TXT") == "txt"
        assert get_file_extension("test") == ""
        assert get_file_extension("test.") == ""

    def test_get_dataframe_info(self, sample_dataframe: pd.DataFrame) -> None:
        """Test getting DataFrame info."""
        info = get_dataframe_info(sample_dataframe)

        assert info["rows"] == 5
        assert info["columns"] == 5
        assert info["column_names"] == ["id", "name", "age", "score", "is_active"]
        assert "dtypes" in info
        assert "memory_usage" in info

    def test_get_dataframe_info_empty(self) -> None:
        """Test getting info from empty DataFrame."""
        df = pd.DataFrame()
        info = get_dataframe_info(df)

        assert info["rows"] == 0
        assert info["columns"] == 0
        assert info["column_names"] == []
