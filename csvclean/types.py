"""Type definitions for csvclean."""

from typing import Any

import pandas as pd

JSONValue = str | int | float | bool | None | list[Any] | dict[str, Any]
JSONDict = dict[str, JSONValue]

FillStrategy = str | int | float | dict[str, Any]
ValidationResult = dict[str, Any]
SummaryStats = dict[str, Any]

SeriesLike = pd.Series
DataFrameLike = pd.DataFrame
