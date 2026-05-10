"""Command-line interface for csvclean."""

import json
import sys

import click

from csvclean import __version__
from csvclean.cleaner import DataCleaner
from csvclean.summarizer import DataSummarizer
from csvclean.utils import read_csv, write_csv
from csvclean.validator import DataValidator


@click.group()
@click.version_option(__version__)
def main() -> None:
    """CSV data cleaning, validation, and summarization tool."""


@main.command()
@click.argument("input_file", type=click.Path(exists=True, dir_okay=False))
@click.option(
    "-o",
    "--output",
    "output_file",
    type=click.Path(dir_okay=False),
    required=True,
    help="Output CSV file path",
)
@click.option(
    "--no-dedup",
    is_flag=True,
    help="Skip duplicate removal",
)
@click.option(
    "--no-fill",
    is_flag=True,
    help="Skip missing value filling",
)
@click.option(
    "--no-infer",
    is_flag=True,
    help="Skip type inference",
)
@click.option(
    "--fill-strategy",
    type=click.Choice(["mean", "median", "mode", "ffill", "bfill"]),
    default="mean",
    help="Strategy for filling missing values",
)
@click.option(
    "--json-stats",
    type=click.Path(dir_okay=False),
    help="Save cleaning statistics to a JSON file",
)
@click.option(
    "-v",
    "--verbose",
    is_flag=True,
    help="Show verbose output",
)
def clean(
    input_file: str,
    output_file: str,
    no_dedup: bool,
    no_fill: bool,
    no_infer: bool,
    fill_strategy: str,
    json_stats: str | None,
    verbose: bool,
) -> None:
    """Clean a CSV file: remove duplicates, fill missing values, and infer types."""
    try:
        df = read_csv(input_file)
        original_rows = len(df)
        original_cols = len(df.columns)

        cleaner = DataCleaner()
        cleaned_df = cleaner.clean(
            df,
            remove_dups=not no_dedup,
            fill_missing=not no_fill,
            fill_strategy=fill_strategy,
            infer_types=not no_infer,
        )

        write_csv(cleaned_df, output_file)

        stats = cleaner.get_stats()

        if verbose:
            click.echo(f"Original: {original_rows} rows, {original_cols} columns")
            click.echo(f"Cleaned: {len(cleaned_df)} rows, {len(cleaned_df.columns)} columns")
            if "duplicates_removed" in stats:
                click.echo(f"Duplicates removed: {stats['duplicates_removed']}")
            if "missing_filled" in stats:
                click.echo(f"Missing values filled: {stats['missing_filled']}")
            if "type_changes" in stats and stats["type_changes"]:
                click.echo("Type changes:")
                for col, change in stats["type_changes"].items():
                    click.echo(f"  {col}: {change}")

        click.echo(f"Cleaned data saved to: {output_file}")

        if json_stats:
            with open(json_stats, "w", encoding="utf-8") as f:
                json.dump(stats, f, indent=2, default=str)
            click.echo(f"Statistics saved to: {json_stats}")

        sys.exit(0)

    except Exception as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)


@main.command()
@click.argument("input_file", type=click.Path(exists=True, dir_okay=False))
@click.option(
    "--schema",
    "schema_file",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="YAML schema file path",
)
@click.option(
    "--fail-fast",
    is_flag=True,
    help="Stop at first validation error",
)
@click.option(
    "--json-report",
    type=click.Path(dir_okay=False),
    help="Save validation report to a JSON file",
)
@click.option(
    "-v",
    "--verbose",
    is_flag=True,
    help="Show detailed validation errors",
)
def validate(
    input_file: str,
    schema_file: str,
    fail_fast: bool,
    json_report: str | None,
    verbose: bool,
) -> None:
    """Validate a CSV file against a YAML schema."""
    try:
        df = read_csv(input_file)

        validator = DataValidator()
        result = validator.validate(df, schema_path=schema_file)

        if json_report:
            with open(json_report, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, default=str)
            click.echo(f"Validation report saved to: {json_report}")

        if result["valid"]:
            click.echo("Validation passed!")
            sys.exit(0)
        else:
            click.echo("Validation failed!", err=True)

            if verbose:
                required = result["required_columns"]
                if not required["valid"]:
                    click.echo("\nMissing required columns:")
                    for col in required["missing_columns"]:
                        click.echo(f"  - {col}")

                type_check = result["column_types"]
                if not type_check["valid"]:
                    click.echo("\nColumn type issues:")
                    for col, info in type_check["columns"].items():
                        if not info["valid"]:
                            click.echo(f"  - {col}: {info}")

                rows = result["rows"]
                if rows["error_count"] > 0:
                    click.echo(f"\nRow validation errors ({rows['error_count']}):")
                    for error in rows["errors"][:20]:
                        click.echo(f"  Row {error['row']}: {error['message']}")
                    if len(rows["errors"]) > 20:
                        click.echo(f"  ... and {len(rows['errors']) - 20} more errors")

            sys.exit(1)

    except Exception as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)


@main.command()
@click.argument("input_file", type=click.Path(exists=True, dir_okay=False))
@click.option(
    "-o",
    "--output",
    "output_file",
    type=click.Path(dir_okay=False),
    required=True,
    help="Output HTML report path",
)
@click.option(
    "--json-summary",
    type=click.Path(dir_okay=False),
    help="Save summary statistics to a JSON file",
)
@click.option(
    "-v",
    "--verbose",
    is_flag=True,
    help="Show summary statistics",
)
def summarize(
    input_file: str,
    output_file: str,
    json_summary: str | None,
    verbose: bool,
) -> None:
    """Generate field statistics and HTML summary for a CSV file."""
    try:
        df = read_csv(input_file)

        summarizer = DataSummarizer()
        summarizer.generate_html_report(df, output_file)

        summary = summarizer.get_summary()

        if verbose:
            metadata = summary["metadata"]
            click.echo("Dataset Summary:")
            click.echo(f"  Rows: {metadata['row_count']}")
            click.echo(f"  Columns: {metadata['column_count']}")
            click.echo(f"  Total cells: {metadata['total_cells']}")
            click.echo(f"  Missing values: {metadata['missing_total']} ({metadata['missing_percentage']}%)")
            click.echo(f"  Duplicate rows: {metadata['duplicate_rows']}")
            click.echo(f"  Memory usage: {metadata['memory_usage_mb']} MB")
            click.echo("\nColumns:")
            for col in summary["columns"]:
                click.echo(f"  - {col['name']} ({col['dtype']}): {col['unique_count']} unique, {col['null_count']} null")

        click.echo(f"HTML report saved to: {output_file}")

        if json_summary:
            with open(json_summary, "w", encoding="utf-8") as f:
                json.dump(summary, f, indent=2, default=str)
            click.echo(f"Summary saved to: {json_summary}")

        sys.exit(0)

    except Exception as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
