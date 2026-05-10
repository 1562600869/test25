"""Custom exceptions for csvclean."""


class CSVCleanError(Exception):
    """Base exception for all csvclean errors."""


class CSVReadError(CSVCleanError):
    """Raised when there's an error reading a CSV file."""


class CSVWriteError(CSVCleanError):
    """Raised when there's an error writing a CSV file."""


class SchemaError(CSVCleanError):
    """Raised when there's an error with the schema definition."""


class ValidationError(CSVCleanError):
    """Raised when data validation fails."""


class TypeInferenceError(CSVCleanError):
    """Raised when type inference fails."""


class ConfigurationError(CSVCleanError):
    """Raised when there's an error in configuration."""
