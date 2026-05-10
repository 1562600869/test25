"""Data summarization functionality for csvclean."""

from datetime import datetime
from typing import Any

import pandas as pd
from jinja2 import Environment, PackageLoader, select_autoescape

from csvclean.utils import ensure_directory


class DataSummarizer:
    """
    A class for generating field statistics and HTML reports for CSV data.

    This class analyzes DataFrames and generates comprehensive summaries
    with statistics for each column.
    """

    def __init__(self) -> None:
        """Initialize the DataSummarizer."""
        self.summary: dict[str, Any] = {}
        self._jinja_env: Environment | None = None

    def _get_jinja_env(self) -> Environment:
        """Get or create the Jinja2 environment."""
        if self._jinja_env is None:
            self._jinja_env = Environment(
                loader=PackageLoader("csvclean", "templates"),
                autoescape=select_autoescape(["html", "xml"]),
            )
        return self._jinja_env

    def generate_summary(self, data_frame: pd.DataFrame) -> dict[str, Any]:
        """
        Generate a comprehensive summary of the DataFrame.

        Args:
            data_frame: The DataFrame to summarize.

        Returns:
            Dictionary containing the summary statistics.
        """
        self.summary = {
            "metadata": self._get_metadata(data_frame),
            "columns": self._get_column_statistics(data_frame),
            "generated_at": datetime.now().isoformat(),
        }
        return self.summary

    def _get_metadata(self, data_frame: pd.DataFrame) -> dict[str, Any]:
        """Get overall DataFrame metadata."""
        total_cells = len(data_frame) * len(data_frame.columns)
        missing_total = int(data_frame.isna().sum().sum())
        dup_count = int(data_frame.duplicated().sum())
        memory_bytes = int(data_frame.memory_usage(deep=True).sum())

        if total_cells > 0:
            missing_percentage = round(float(missing_total / total_cells * 100), 2)
        else:
            missing_percentage = 0.0

        return {
            "row_count": len(data_frame),
            "column_count": len(data_frame.columns),
            "total_cells": total_cells,
            "missing_total": missing_total,
            "missing_percentage": missing_percentage,
            "duplicate_rows": dup_count,
            "memory_usage_mb": round(float(memory_bytes / (1024 * 1024)), 4),
            "column_names": list(data_frame.columns),
        }

    def _get_column_statistics(self, data_frame: pd.DataFrame) -> list[dict[str, Any]]:
        """Get statistics for each column."""
        columns: list[dict[str, Any]] = []

        for col_name in data_frame.columns:
            series = data_frame[col_name]
            col_stats = self._analyze_column(col_name, series)
            columns.append(col_stats)

        return columns

    def _analyze_column(self, col_name: str, series: pd.Series) -> dict[str, Any]:
        """Analyze a single column and return its statistics."""
        is_numeric = pd.api.types.is_numeric_dtype(series)
        is_datetime = pd.api.types.is_datetime64_any_dtype(series)
        is_boolean = pd.api.types.is_bool_dtype(series)

        null_count_val = int(series.isna().sum())
        series_len = len(series)
        unique_count_val = int(series.nunique())

        stats: dict[str, Any] = {
            "name": col_name,
            "dtype": str(series.dtype),
            "is_numeric": is_numeric,
            "is_datetime": is_datetime,
            "is_boolean": is_boolean,
            "non_null_count": int(series.count()),
            "null_count": null_count_val,
            "null_percentage": round(float(null_count_val / series_len * 100), 2)
            if series_len > 0
            else 0.0,
            "unique_count": unique_count_val,
            "unique_percentage": round(float(unique_count_val / series_len * 100), 2)
            if series_len > 0
            else 0.0,
        }

        if is_numeric and not is_boolean:
            stats.update(self._get_numeric_stats(series))
        elif is_datetime:
            stats.update(self._get_datetime_stats(series))
        else:
            stats.update(self._get_categorical_stats(series))

        return stats

    def _get_numeric_stats(self, series: pd.Series) -> dict[str, Any]:
        """Get statistics for a numeric column."""
        clean_series = series.dropna()

        if len(clean_series) == 0:
            return {
                "mean": None,
                "median": None,
                "std": None,
                "min": None,
                "max": None,
                "q25": None,
                "q50": None,
                "q75": None,
                "positive_count": 0,
                "negative_count": 0,
                "zero_count": 0,
            }

        return {
            "mean": round(float(clean_series.mean()), 4) if not pd.isna(clean_series.mean()) else None,
            "median": round(float(clean_series.median()), 4) if not pd.isna(clean_series.median()) else None,
            "std": round(float(clean_series.std()), 4) if not pd.isna(clean_series.std()) else None,
            "min": float(clean_series.min()) if not pd.isna(clean_series.min()) else None,
            "max": float(clean_series.max()) if not pd.isna(clean_series.max()) else None,
            "q25": round(float(clean_series.quantile(0.25)), 4) if not pd.isna(clean_series.quantile(0.25)) else None,
            "q50": round(float(clean_series.quantile(0.50)), 4) if not pd.isna(clean_series.quantile(0.50)) else None,
            "q75": round(float(clean_series.quantile(0.75)), 4) if not pd.isna(clean_series.quantile(0.75)) else None,
            "positive_count": int((clean_series > 0).sum()),
            "negative_count": int((clean_series < 0).sum()),
            "zero_count": int((clean_series == 0).sum()),
        }

    def _get_datetime_stats(self, series: pd.Series) -> dict[str, Any]:
        """Get statistics for a datetime column."""
        clean_series = series.dropna()

        if len(clean_series) == 0:
            return {
                "min_date": None,
                "max_date": None,
                "date_range_days": None,
            }

        min_date = clean_series.min()
        max_date = clean_series.max()

        return {
            "min_date": str(min_date),
            "max_date": str(max_date),
            "date_range_days": int((max_date - min_date).days) if hasattr(max_date - min_date, "days") else None,
        }

    def _get_categorical_stats(self, series: pd.Series) -> dict[str, Any]:
        """Get statistics for a categorical/text column."""
        clean_series = series.dropna().astype(str)

        if len(clean_series) == 0:
            return {
                "top_values": [],
                "avg_length": None,
                "min_length": None,
                "max_length": None,
            }

        value_counts = clean_series.value_counts().head(10)
        top_values = [
            {"value": str(val), "count": int(count)}
            for val, count in value_counts.items()
        ]

        lengths = clean_series.str.len()

        return {
            "top_values": top_values,
            "avg_length": round(float(lengths.mean()), 2) if not lengths.empty else None,
            "min_length": int(lengths.min()) if not lengths.empty else None,
            "max_length": int(lengths.max()) if not lengths.empty else None,
        }

    def _render_html_template(self, summary: dict[str, Any]) -> str:
        """Render the HTML report using Jinja2 template."""
        env = Environment(
            autoescape=select_autoescape(["html", "xml"]),
        )

        html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CSV Data Summary Report</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container { background: white; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); padding: 30px; }
        h1 { color: #2c3e50; margin-bottom: 10px; }
        .subtitle { color: #7f8c8d; margin-bottom: 30px; font-size: 0.9em; }
        .section { margin-bottom: 40px; }
        .section-title { font-size: 1.4em; color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 10px; margin-bottom: 20px; }
        .metadata-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; }
        .metadata-card { background: #f8f9fa; padding: 15px; border-radius: 6px; border-left: 4px solid #3498db; }
        .metadata-label { font-size: 0.85em; color: #7f8c8d; text-transform: uppercase; }
        .metadata-value { font-size: 1.5em; font-weight: bold; color: #2c3e50; }
        .columns-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(350px, 1fr)); gap: 20px; }
        .column-card { background: #fff; border: 1px solid #e0e0e0; border-radius: 8px; padding: 20px; }
        .column-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
        .column-name { font-size: 1.2em; font-weight: bold; color: #2c3e50; }
        .column-type { background: #e8f4fd; color: #2980b9; padding: 3px 10px; border-radius: 12px; font-size: 0.8em; }
        .column-stats { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
        .stat-item { background: #f8f9fa; padding: 10px; border-radius: 4px; }
        .stat-label { font-size: 0.75em; color: #7f8c8d; text-transform: uppercase; }
        .stat-value { font-weight: bold; color: #34495e; }
        .top-values { margin-top: 15px; }
        .top-values-title { font-size: 0.9em; color: #7f8c8d; margin-bottom: 8px; }
        .top-value-list { list-style: none; }
        .top-value-item { display: flex; justify-content: space-between; padding: 5px 0; border-bottom: 1px solid #eee; }
        .bar-container { background: #e0e0e0; height: 8px; border-radius: 4px; overflow: hidden; margin-top: 5px; }
        .bar { background: #3498db; height: 100%; }
        .missing-bar { background: #e74c3c; height: 100%; }
        .alert { padding: 15px; border-radius: 6px; margin-bottom: 20px; }
        .alert-warning { background: #fff3cd; color: #856404; border: 1px solid #ffeeba; }
        .alert-danger { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        .alert-success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        @media (max-width: 768px) {
            .columns-grid { grid-template-columns: 1fr; }
            body { padding: 10px; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>CSV Data Summary Report</h1>
        <p class="subtitle">Generated at: {{ summary.generated_at }}</p>

        <div class="section">
            <h2 class="section-title">Dataset Overview</h2>
            <div class="metadata-grid">
                <div class="metadata-card">
                    <div class="metadata-label">Total Rows</div>
                    <div class="metadata-value">{{ summary.metadata.row_count }}</div>
                </div>
                <div class="metadata-card">
                    <div class="metadata-label">Total Columns</div>
                    <div class="metadata-value">{{ summary.metadata.column_count }}</div>
                </div>
                <div class="metadata-card">
                    <div class="metadata-label">Total Cells</div>
                    <div class="metadata-value">{{ summary.metadata.total_cells }}</div>
                </div>
                <div class="metadata-card">
                    <div class="metadata-label">Missing Values</div>
                    <div class="metadata-value">{{ summary.metadata.missing_total }} ({{ summary.metadata.missing_percentage }}%)</div>
                </div>
                <div class="metadata-card">
                    <div class="metadata-label">Duplicate Rows</div>
                    <div class="metadata-value">{{ summary.metadata.duplicate_rows }}</div>
                </div>
                <div class="metadata-card">
                    <div class="metadata-label">Memory Usage</div>
                    <div class="metadata-value">{{ summary.metadata.memory_usage_mb }} MB</div>
                </div>
            </div>
        </div>

        {% if summary.metadata.missing_percentage > 20 %}
        <div class="alert alert-warning">
            <strong>Warning:</strong> This dataset has {{ summary.metadata.missing_percentage }}% missing values.
        </div>
        {% endif %}

        {% if summary.metadata.duplicate_rows > 0 %}
        <div class="alert alert-warning">
            <strong>Warning:</strong> Found {{ summary.metadata.duplicate_rows }} duplicate rows.
        </div>
        {% endif %}

        <div class="section">
            <h2 class="section-title">Column Statistics</h2>
            <div class="columns-grid">
                {% for col in summary.columns %}
                <div class="column-card">
                    <div class="column-header">
                        <span class="column-name">{{ col.name }}</span>
                        <span class="column-type">{{ col.dtype }}</span>
                    </div>

                    <div class="column-stats">
                        <div class="stat-item">
                            <div class="stat-label">Non-Null</div>
                            <div class="stat-value">{{ col.non_null_count }} ({{ 100 - col.null_percentage }}%)</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-label">Null</div>
                            <div class="stat-value">{{ col.null_count }} ({{ col.null_percentage }}%)</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-label">Unique</div>
                            <div class="stat-value">{{ col.unique_count }} ({{ col.unique_percentage }}%)</div>
                        </div>
                        {% if col.is_numeric %}
                        <div class="stat-item">
                            <div class="stat-label">Mean</div>
                            <div class="stat-value">{{ col.mean }}</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-label">Median</div>
                            <div class="stat-value">{{ col.median }}</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-label">Std Dev</div>
                            <div class="stat-value">{{ col.std }}</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-label">Min</div>
                            <div class="stat-value">{{ col.min }}</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-label">Max</div>
                            <div class="stat-value">{{ col.max }}</div>
                        </div>
                        {% endif %}
                        {% if col.is_datetime %}
                        <div class="stat-item">
                            <div class="stat-label">Min Date</div>
                            <div class="stat-value">{{ col.min_date }}</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-label">Max Date</div>
                            <div class="stat-value">{{ col.max_date }}</div>
                        </div>
                        {% if col.date_range_days is not none %}
                        <div class="stat-item">
                            <div class="stat-label">Range</div>
                            <div class="stat-value">{{ col.date_range_days }} days</div>
                        </div>
                        {% endif %}
                        {% endif %}
                        {% if col.avg_length is not none %}
                        <div class="stat-item">
                            <div class="stat-label">Avg Length</div>
                            <div class="stat-value">{{ col.avg_length }}</div>
                        </div>
                        {% endif %}
                    </div>

                    {% if col.top_values %}
                    <div class="top-values">
                        <div class="top-values-title">Top Values:</div>
                        <ul class="top-value-list">
                            {% for tv in col.top_values %}
                            <li class="top-value-item">
                                <span>{{ tv.value }}</span>
                                <span>{{ tv.count }}</span>
                            </li>
                            {% endfor %}
                        </ul>
                    </div>
                    {% endif %}
                </div>
                {% endfor %}
            </div>
        </div>
    </div>
</body>
</html>
"""
        template = env.from_string(html_template)
        return template.render(summary=summary)

    def generate_html_report(
        self, data_frame: pd.DataFrame, output_path: str
    ) -> str:
        """
        Generate an HTML summary report.

        Args:
            data_frame: The DataFrame to summarize.
            output_path: Path where the HTML report should be saved.

        Returns:
            The HTML content as a string.
        """
        summary = self.generate_summary(data_frame)
        html_content = self._render_html_template(summary)

        ensure_directory(output_path)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        return html_content

    def get_summary(self) -> dict[str, Any]:
        """Get the summary from the last generation."""
        return dict(self.summary)
