"""Tests for DataSummarizer class."""

from pathlib import Path

import pandas as pd

from csvclean.summarizer import DataSummarizer


class TestDataSummarizer:
    """Tests for DataSummarizer functionality."""

    def test_init(self) -> None:
        """Test DataSummarizer initialization."""
        summarizer = DataSummarizer()
        assert summarizer.summary == {}

    def test_generate_summary_metadata(self, sample_dataframe: pd.DataFrame) -> None:
        """Test generating summary with correct metadata."""
        summarizer = DataSummarizer()
        summary = summarizer.generate_summary(sample_dataframe)

        assert "metadata" in summary
        assert "columns" in summary
        assert "generated_at" in summary
        assert summary["metadata"]["row_count"] == 5
        assert summary["metadata"]["column_count"] == 5

    def test_generate_summary_numeric_column(self, sample_dataframe: pd.DataFrame) -> None:
        """Test summary statistics for numeric columns."""
        summarizer = DataSummarizer()
        summary = summarizer.generate_summary(sample_dataframe)

        age_stats = next(c for c in summary["columns"] if c["name"] == "age")
        assert age_stats["is_numeric"] is True
        assert "mean" in age_stats
        assert "median" in age_stats
        assert "std" in age_stats
        assert "min" in age_stats
        assert "max" in age_stats

    def test_generate_summary_boolean_column(self, sample_dataframe: pd.DataFrame) -> None:
        """Test summary statistics for boolean columns."""
        summarizer = DataSummarizer()
        summary = summarizer.generate_summary(sample_dataframe)

        active_stats = next(c for c in summary["columns"] if c["name"] == "is_active")
        assert active_stats["is_boolean"] is True

    def test_generate_summary_text_column(self, sample_dataframe: pd.DataFrame) -> None:
        """Test summary statistics for text columns."""
        summarizer = DataSummarizer()
        summary = summarizer.generate_summary(sample_dataframe)

        name_stats = next(c for c in summary["columns"] if c["name"] == "name")
        assert name_stats["is_numeric"] is False
        assert name_stats["is_datetime"] is False
        assert "top_values" in name_stats
        assert "avg_length" in name_stats

    def test_generate_summary_with_missing_values(self, dataframe_with_missing: pd.DataFrame) -> None:
        """Test summary for DataFrame with missing values."""
        summarizer = DataSummarizer()
        summary = summarizer.generate_summary(dataframe_with_missing)

        assert summary["metadata"]["missing_total"] > 0
        assert summary["metadata"]["missing_percentage"] > 0

    def test_generate_summary_with_duplicates(self, dataframe_with_duplicates: pd.DataFrame) -> None:
        """Test summary for DataFrame with duplicates."""
        summarizer = DataSummarizer()
        summary = summarizer.generate_summary(dataframe_with_duplicates)

        assert summary["metadata"]["duplicate_rows"] > 0

    def test_generate_summary_empty_dataframe(self) -> None:
        """Test summary for empty DataFrame."""
        summarizer = DataSummarizer()
        df = pd.DataFrame()
        summary = summarizer.generate_summary(df)

        assert summary["metadata"]["row_count"] == 0
        assert summary["metadata"]["column_count"] == 0
        assert summary["metadata"]["missing_total"] == 0
        assert summary["metadata"]["missing_percentage"] == 0

    def test_generate_summary_column_null_count(self, dataframe_with_missing: pd.DataFrame) -> None:
        """Test null count in column statistics."""
        summarizer = DataSummarizer()
        summary = summarizer.generate_summary(dataframe_with_missing)

        numeric_stats = next(c for c in summary["columns"] if c["name"] == "numeric")
        assert numeric_stats["null_count"] == 1
        assert numeric_stats["null_percentage"] == 20.0

    def test_generate_summary_column_unique_count(self, dataframe_with_duplicates: pd.DataFrame) -> None:
        """Test unique count in column statistics."""
        summarizer = DataSummarizer()
        summary = summarizer.generate_summary(dataframe_with_duplicates)

        id_stats = next(c for c in summary["columns"] if c["name"] == "id")
        assert id_stats["unique_count"] == 3

    def test_generate_html_report(self, tmp_path: Path, sample_dataframe: pd.DataFrame) -> None:
        """Test generating HTML report."""
        summarizer = DataSummarizer()
        output_file = tmp_path / "report.html"
        html_content = summarizer.generate_html_report(sample_dataframe, str(output_file))

        assert output_file.exists()
        assert "<html" in html_content
        assert "CSV Data Summary Report" in html_content

    def test_generate_html_report_creates_directory(
        self, tmp_path: Path, sample_dataframe: pd.DataFrame
    ) -> None:
        """Test that HTML report creates parent directory if needed."""
        summarizer = DataSummarizer()
        nested_output = tmp_path / "nested" / "path" / "report.html"
        summarizer.generate_html_report(sample_dataframe, str(nested_output))

        assert nested_output.exists()

    def test_get_summary(self, sample_dataframe: pd.DataFrame) -> None:
        """Test getting summary after generation."""
        summarizer = DataSummarizer()
        summarizer.generate_summary(sample_dataframe)
        summary = summarizer.get_summary()

        assert "metadata" in summary
        assert "columns" in summary

    def test_get_summary_returns_copy(self, sample_dataframe: pd.DataFrame) -> None:
        """Test that get_summary returns a copy."""
        summarizer = DataSummarizer()
        summarizer.generate_summary(sample_dataframe)
        summary1 = summarizer.get_summary()
        summary1["test_key"] = "test_value"
        summary2 = summarizer.get_summary()

        assert "test_key" not in summary2

    def test_numeric_stats_with_all_null(self) -> None:
        """Test numeric statistics when all values are null."""
        summarizer = DataSummarizer()
        df = pd.DataFrame({"col": pd.Series([None, None, None], dtype=float)})
        summary = summarizer.generate_summary(df)

        col_stats = summary["columns"][0]
        assert col_stats["mean"] is None
        assert col_stats["median"] is None
        assert col_stats["std"] is None

    def test_datetime_stats(self) -> None:
        """Test datetime column statistics."""
        summarizer = DataSummarizer()
        df = pd.DataFrame(
            {
                "date": pd.to_datetime([
                    "2023-01-01",
                    "2023-01-15",
                    "2023-02-01",
                ])
            }
        )
        summary = summarizer.generate_summary(df)

        date_stats = summary["columns"][0]
        assert date_stats["is_datetime"] is True
        assert date_stats["min_date"] is not None
        assert date_stats["max_date"] is not None

    def test_datetime_stats_all_null(self) -> None:
        """Test datetime statistics when all values are null."""
        summarizer = DataSummarizer()
        df = pd.DataFrame({"date": pd.Series([None, None, None], dtype="datetime64[ns]")})
        summary = summarizer.generate_summary(df)

        date_stats = summary["columns"][0]
        assert date_stats["min_date"] is None
        assert date_stats["max_date"] is None

    def test_categorical_stats_all_null(self) -> None:
        """Test categorical statistics when all values are null."""
        summarizer = DataSummarizer()
        df = pd.DataFrame({"text": [None, None, None]})
        summary = summarizer.generate_summary(df)

        text_stats = summary["columns"][0]
        assert text_stats["top_values"] == []
        assert text_stats["avg_length"] is None
