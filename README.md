# csvclean

A powerful CSV data cleaning tool with validation and summarization capabilities.

## Features

- **Clean**: Remove duplicates, fill missing values, and infer data types automatically
- **Validate**: Validate CSV data against YAML Schema definitions
- **Summarize**: Generate comprehensive field statistics with HTML output

## Installation

```bash
pip install csvclean
```

## Quick Start

### Clean a CSV file

```bash
csvclean clean input.csv -o output.csv
```

### Validate with YAML Schema

```bash
csvclean validate input.csv --schema schema.yaml
```

### Generate HTML summary

```bash
csvclean summarize input.csv -o report.html
```

## Development

### Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### Run Tests

```bash
pytest
```

### Type Check

```bash
mypy --strict csvclean
```

### Lint

```bash
ruff check csvclean tests
```

### Build Documentation

```bash
cd docs && make html
```

## License

MIT License
