"""Data cleaning functionality for csvclean."""

from typing import Any

import pandas as pd

from csvclean.exceptions import TypeInferenceError


class DataCleaner:
    """
    A class for cleaning CSV data with various operations.

    This class provides methods for removing duplicates, filling missing values,
    and inferring data types for DataFrames.
    """

    def __init__(self) -> None:
        """Initialize the DataCleaner."""
        self.stats: dict[str, Any] = {}

    def remove_duplicates(
        self,
        data_frame: pd.DataFrame,
        subset: list[str] | None = None,
        keep: str = "first",
    ) -> pd.DataFrame:
        """
        Remove duplicate rows from the DataFrame.

        Args:
            data_frame: The DataFrame to clean.
            subset: Columns to consider for identifying duplicates.
                If None, all columns are used.
            keep: Which duplicate to keep. Options: 'first', 'last', False.

        Returns:
            DataFrame with duplicates removed.
        """
        original_count = len(data_frame)
        result = data_frame.drop_duplicates(subset=subset, keep=keep)
        removed_count = original_count - len(result)

        self.stats["duplicates_removed"] = removed_count
        self.stats["original_rows"] = original_count
        self.stats["rows_after_dedup"] = len(result)

        return result

    def fill_missing_values(
        self,
        data_frame: pd.DataFrame,
        strategy: str | int | float | dict[str, Any] = "mean",
    ) -> pd.DataFrame:
        """
        Fill missing values in the DataFrame.

        Args:
            data_frame: The DataFrame with missing values.
            strategy: The filling strategy. Can be:
                - 'mean': Fill with mean (numeric columns)
                - 'median': Fill with median (numeric columns)
                - 'mode': Fill with mode
                - 'ffill': Forward fill
                - 'bfill': Backward fill
                - int/float: Fill with a constant value
                - dict: Column-specific strategies {column: strategy}

        Returns:
            DataFrame with missing values filled.
        """
        result = data_frame.copy()
        missing_before = result.isna().sum().sum()

        if isinstance(strategy, dict):
            for column, col_strategy in strategy.items():
                if column in result.columns:
                    result[column] = self._fill_column(result[column], col_strategy)
        else:
            for column in result.columns:
                result[column] = self._fill_column(result[column], strategy)

        missing_after = result.isna().sum().sum()
        self.stats["missing_filled"] = missing_before - missing_after
        self.stats["missing_before"] = missing_before
        self.stats["missing_after"] = missing_after

        return result

    def _fill_column(
        self, series: pd.Series, strategy: str | int | float
    ) -> pd.Series:
        """Fill missing values in a single column."""
        if series.isna().sum() == 0:
            return series

        result = series.copy()

        if isinstance(strategy, (int, float)):
            return result.fillna(strategy)

        if strategy == "mean":
            if pd.api.types.is_numeric_dtype(series):
                return result.fillna(series.mean())
            return result.fillna(series.mode()[0] if len(series.mode()) > 0 else "")
        if strategy == "median":
            if pd.api.types.is_numeric_dtype(series):
                return result.fillna(series.median())
            return result.fillna(series.mode()[0] if len(series.mode()) > 0 else "")
        if strategy == "mode":
            mode_val = series.mode()
            if len(mode_val) > 0:
                return result.fillna(mode_val[0])
            return result
        if strategy == "ffill":
            return result.ffill().bfill()
        if strategy == "bfill":
            return result.bfill().ffill()

        return result.fillna(strategy)

    def infer_types(self, data_frame: pd.DataFrame) -> pd.DataFrame:
        """
        Infer and convert data types in the DataFrame.

        Args:
            data_frame: The DataFrame to process.

        Returns:
            DataFrame with inferred data types.

        Raises:
            TypeInferenceError: If type inference fails for any column.
        """
        result = data_frame.copy()
        type_changes: dict[str, str] = {}

        for column in result.columns:
            original_type = str(result[column].dtype)
            try:
                converted = self._infer_column_type(result[column])
                new_type = str(converted.dtype)
                if original_type != new_type:
                    type_changes[column] = f"{original_type} -> {new_type}"
                result[column] = converted
            except Exception as exc:
                raise TypeInferenceError(
                    f"Failed to infer type for column '{column}'"
                ) from exc

        self.stats["type_changes"] = type_changes
        return result

    def _infer_column_type(self, series: pd.Series) -> pd.Series:
        """Try to infer and convert the type of a single column."""
        if series.isna().all():
            return series

        non_null = series.dropna()
        if len(non_null) == 0:
            return series

        try:
            numeric = pd.to_numeric(non_null, errors="coerce")
            if not numeric.isna().any():
                return pd.to_numeric(series, errors="coerce")
        except Exception:
            pass

        try:
            datetime = pd.to_datetime(non_null, errors="coerce")
            if not datetime.isna().any():
                return pd.to_datetime(series, errors="coerce")
        except Exception:
            pass

        try:
            bool_values = non_null.astype(str).str.lower()
            unique_bools = bool_values.unique()
            if set(unique_bools).issubset({"true", "false", "1", "0", "yes", "no"}):
                return series.astype(str).str.lower().map(
                    lambda x: True if x in {"true", "1", "yes"}
                    else False if x in {"false", "0", "no"}
                    else pd.NA
                )
        except Exception:
            pass

        return series

    def clean(
        self,
        data_frame: pd.DataFrame,
        remove_dups: bool = True,
        fill_missing: bool = True,
        fill_strategy: str | int | float | dict[str, Any] = "mean",
        infer_types: bool = True,
    ) -> pd.DataFrame:
        """
        Apply all cleaning operations.

        Args:
            data_frame: The DataFrame to clean.
            remove_dups: Whether to remove duplicates.
            fill_missing: Whether to fill missing values.
            fill_strategy: Strategy for filling missing values.
            infer_types: Whether to infer data types.

        Returns:
            Cleaned DataFrame.
        """
        self.stats = {"operations": []}
        result = data_frame

        if remove_dups:
            result = self.remove_duplicates(result)
            self.stats["operations"].append("remove_duplicates")

        if fill_missing:
            result = self.fill_missing_values(result, fill_strategy)
            self.stats["operations"].append("fill_missing_values")

        if infer_types:
            result = self.infer_types(result)
            self.stats["operations"].append("infer_types")

        return result

    def get_stats(self) -> dict[str, Any]:
        """Get the statistics from the last cleaning operation."""
        return self.stats.copy()
