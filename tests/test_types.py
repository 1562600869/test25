"""Tests for types module."""


import pandas as pd

from csvclean import types


def test_json_value_type() -> None:
    """Test JSONValue type is importable."""
    test_value: types.JSONValue = "test"
    assert test_value == "test"

    test_number: types.JSONValue = 123
    assert test_number == 123

    test_list: types.JSONValue = [1, 2, 3]
    assert test_list == [1, 2, 3]

    test_dict: types.JSONValue = {"key": "value"}
    assert test_dict == {"key": "value"}


def test_json_dict_type() -> None:
    """Test JSONDict type is importable."""
    test_dict: types.JSONDict = {"key": "value", "number": 123, "list": [1, 2, 3]}
    assert test_dict["key"] == "value"


def test_fill_strategy_type() -> None:
    """Test FillStrategy type is importable."""
    strategy_str: types.FillStrategy = "mean"
    assert strategy_str == "mean"

    strategy_constant: types.FillStrategy = 0
    assert strategy_constant == 0

    strategy_dict: types.FillStrategy = {"col1": "mean", "col2": 0}
    assert strategy_dict == {"col1": "mean", "col2": 0}


def test_validation_result_type() -> None:
    """Test ValidationResult type is importable."""
    result: types.ValidationResult = {"valid": True, "error_count": 0}
    assert result["valid"] is True


def test_summary_stats_type() -> None:
    """Test SummaryStats type is importable."""
    stats: types.SummaryStats = {"row_count": 10, "column_count": 5}
    assert stats["row_count"] == 10


def test_series_like_type() -> None:
    """Test SeriesLike type is importable."""
    series: types.SeriesLike = pd.Series([1, 2, 3])
    assert len(series) == 3


def test_dataframe_like_type() -> None:
    """Test DataFrameLike type is importable."""
    df: types.DataFrameLike = pd.DataFrame({"col1": [1, 2, 3]})
    assert len(df) == 3
