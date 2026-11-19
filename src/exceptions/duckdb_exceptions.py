
import logging
import duckdb

logger = logging.getLogger(__name__)


class DuckDBExceptionHandler:
    """Centralised handler for DuckDB database exceptions."""

    @staticmethod
    def handle_exception(
        exception: Exception,
        operation: str = "Database operation"
    ) -> None:
        """Log the exception and re-raise it."""

        if isinstance(exception, duckdb.BinderException):
            error_type = "BINDER ERROR"
            description = "Invalid column or SQL reference"

        elif isinstance(exception, duckdb.ParserException):
            error_type = "PARSER ERROR"
            description = "Invalid SQL syntax"

        elif isinstance(exception, duckdb.CatalogException):
            error_type = "CATALOG ERROR"
            description = "Missing database object"

        elif isinstance(exception, duckdb.ConversionException):
            error_type = "CONVERSION ERROR"
            description = "Invalid data type conversion"

        elif isinstance(exception, duckdb.IOException):
            error_type = "I/O ERROR"
            description = "Database or filesystem access failure"

        elif isinstance(exception, duckdb.ConstraintException):
            error_type = "CONSTRAINT ERROR"
            description = "Database constraint violation"

        elif isinstance(exception, duckdb.Error):
            error_type = "DUCKDB ERROR"
            description = "Other DuckDB database error"

        else:
            error_type = "UNEXPECTED ERROR"
            description = "Unexpected application error"

        logger.error(
            "%s | Operation: %s | %s | Details: %s",
            error_type,
            operation,
            description,
            exception
        )
