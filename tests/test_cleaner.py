"""Tests for DataCleaner class."""

import pandas as pd

from csvclean.cleaner import DataCleaner


class TestDataCleaner:
    """Tests for DataCleaner functionality."""

    def test_init(self) -> None:
        """Test DataCleaner initialization."""
        cleaner = DataCleaner()
        assert cleaner.stats == {}

    def test_remove_duplicates(self, dataframe_with_duplicates: pd.DataFrame) -> None:
        """Test duplicate removal."""
        cleaner = DataCleaner()
        result = cleaner.remove_duplicates(dataframe_with_duplicates)

        assert len(result) == 3
        assert cleaner.stats["duplicates_removed"] == 3
        assert cleaner.stats["original_rows"] == 6
        assert cleaner.stats["rows_after_dedup"] == 3

    def test_remove_duplicates_with_subset(self, dataframe_with_duplicates: pd.DataFrame) -> None:
        """Test duplicate removal with subset of columns."""
        cleaner = DataCleaner()
        result = cleaner.remove_duplicates(dataframe_with_duplicates, subset=["id"])

        assert len(result) == 3

    def test_remove_duplicates_no_duplicates(self, sample_dataframe: pd.DataFrame) -> None:
        """Test duplicate removal when no duplicates exist."""
        cleaner = DataCleaner()
        result = cleaner.remove_duplicates(sample_dataframe)

        assert len(result) == len(sample_dataframe)
        assert cleaner.stats["duplicates_removed"] == 0

    def test_fill_missing_values_mean(self, dataframe_with_missing: pd.DataFrame) -> None:
        """Test filling missing values with mean."""
        cleaner = DataCleaner()
        result = cleaner.fill_missing_values(dataframe_with_missing, strategy="mean")

        assert result["numeric"].isna().sum() == 0

    def test_fill_missing_values_median(self, dataframe_with_missing: pd.DataFrame) -> None:
        """Test filling missing values with median."""
        cleaner = DataCleaner()
        result = cleaner.fill_missing_values(dataframe_with_missing, strategy="median")

        assert result["numeric"].isna().sum() == 0

    def test_fill_missing_values_mode(self, dataframe_with_missing: pd.DataFrame) -> None:
        """Test filling missing values with mode."""
        cleaner = DataCleaner()
        result = cleaner.fill_missing_values(dataframe_with_missing, strategy="mode")

        assert result["numeric_with_mode"].isna().sum() == 0

    def test_fill_missing_values_constant(self, dataframe_with_missing: pd.DataFrame) -> None:
        """Test filling missing values with constant."""
        cleaner = DataCleaner()
        result = cleaner.fill_missing_values(dataframe_with_missing, strategy=0)

        assert result["numeric"].isna().sum() == 0
        assert result["numeric"].iloc[2] == 0

    def test_fill_missing_values_ffill(self, dataframe_with_missing: pd.DataFrame) -> None:
        """Test filling missing values with forward fill."""
        cleaner = DataCleaner()
        result = cleaner.fill_missing_values(dataframe_with_missing, strategy="ffill")

        assert result["numeric"].isna().sum() == 0

    def test_fill_missing_values_bfill(self, dataframe_with_missing: pd.DataFrame) -> None:
        """Test filling missing values with backward fill."""
        cleaner = DataCleaner()
        result = cleaner.fill_missing_values(dataframe_with_missing, strategy="bfill")

        assert result["numeric"].isna().sum() == 0

    def test_fill_missing_values_dict(self, dataframe_with_missing: pd.DataFrame) -> None:
        """Test filling missing values with column-specific strategies."""
        cleaner = DataCleaner()
        result = cleaner.fill_missing_values(
            dataframe_with_missing,
            strategy={"numeric": "mean", "text": "unknown"},
        )

        assert result["numeric"].isna().sum() == 0

    def test_infer_types_numeric(self, dataframe_for_type_inference: pd.DataFrame) -> None:
        """Test type inference for numeric strings."""
        cleaner = DataCleaner()
        result = cleaner.infer_types(dataframe_for_type_inference)

        assert pd.api.types.is_numeric_dtype(result["numeric_str"])

    def test_infer_types_datetime(self, dataframe_for_type_inference: pd.DataFrame) -> None:
        """Test type inference for datetime strings."""
        cleaner = DataCleaner()
        result = cleaner.infer_types(dataframe_for_type_inference)

        assert pd.api.types.is_datetime64_any_dtype(result["datetime_str"])

    def test_get_stats(self, dataframe_with_duplicates: pd.DataFrame) -> None:
        """Test getting statistics after cleaning."""
        cleaner = DataCleaner()
        cleaner.remove_duplicates(dataframe_with_duplicates)
        stats = cleaner.get_stats()

        assert "duplicates_removed" in stats
        assert "original_rows" in stats
        assert "rows_after_dedup" in stats

    def test_clean_all_operations(self, sample_dataframe: pd.DataFrame) -> None:
        """Test clean method with all operations enabled."""
        cleaner = DataCleaner()
        cleaner.clean(sample_dataframe)

        stats = cleaner.get_stats()
        assert "operations" in stats
        assert len(stats["operations"]) == 3

    def test_clean_selected_operations(self, sample_dataframe: pd.DataFrame) -> None:
        """Test clean method with selected operations."""
        cleaner = DataCleaner()
        cleaner.clean(
            sample_dataframe,
            remove_dups=True,
            fill_missing=False,
            infer_types=False,
        )

        stats = cleaner.get_stats()
        assert stats["operations"] == ["remove_duplicates"]

    def test_fill_column_no_missing(self) -> None:
        """Test filling column with no missing values."""
        cleaner = DataCleaner()
        series = pd.Series([1, 2, 3, 4, 5])
        result = cleaner._fill_column(series, "mean")

        pd.testing.assert_series_equal(result, series)

    def test_infer_column_type_all_null(self) -> None:
        """Test type inference on column with all null values."""
        cleaner = DataCleaner()
        series = pd.Series([None, None, None])
        result = cleaner._infer_column_type(series)

        assert len(result) == 3
