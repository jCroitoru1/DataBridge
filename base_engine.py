import polars as pl
import pydantic as pyd

from abc import ABC, abstractmethod
from typing import Any


class BaseEngine(ABC):
    """
    Abstract base engine for database connectivity,
    data retrieval, and metadata extraction.

    All database-specific engines must implement
    the required abstract methods.
    """

    def __init__(self, connection: Any):
        self.connection = connection

    # ==========================================
    # Connection Management
    # ==========================================

    @abstractmethod
    def test_connection(self) -> bool:
        """Verify that the database connection is active."""
        raise NotImplementedError

    @abstractmethod
    def close_connection(self) -> None:
        """Close the database connection."""
        raise NotImplementedError

    # ==========================================
    # Data Retrieval
    # ==========================================

    @abstractmethod
    def execute_query(
        self,
        query: str
    ) -> pl.DataFrame:
        """Execute a read query and return a Polars DataFrame."""
        raise NotImplementedError

    @abstractmethod
    def read_table(
        self,
        table_name: str,
        columns: list[str] | None = None,
        limit: int | None = None
    ) -> pl.DataFrame:
        """Retrieve all or a subset of table records."""
        raise NotImplementedError

    # ==========================================
    # Table Metadata
    # ==========================================

    @abstractmethod
    def table_exists(
        self,
        table_name: str
    ) -> bool:
        """Determine whether a table exists."""
        raise NotImplementedError

    @abstractmethod
    def get_schema(
        self,
        table_name: str
    ) -> dict[str, str]:
        """Return column names and normalized data types."""
        raise NotImplementedError

    @abstractmethod
    def get_row_count(
        self,
        table_name: str
    ) -> int:
        """Return the exact number of rows in a table."""
        raise NotImplementedError

    def get_column_count(
        self,
        table_name: str
    ) -> int:
        """Return the number of columns in a table."""
        return len(self.get_schema(table_name))

    def get_table_size(
        self,
        table_name: str
    ) -> tuple[int, int]:
        """Return table dimensions as (rows, columns)."""

        return (
            self.get_row_count(table_name),
            self.get_column_count(table_name)
        )

    @abstractmethod
    def get_primary_keys(
        self,
        table_name: str
    ) -> list[str]:
        """Return the declared primary key columns."""
        raise NotImplementedError

    # ==========================================
    # Data Profiling
    # ==========================================

    @abstractmethod
    def get_null_counts(
        self,
        table_name: str
    ) -> dict[str, int]:
        """Return null counts for each column."""
        raise NotImplementedError

    @abstractmethod
    def get_unique_counts(
        self,
        table_name: str
    ) -> dict[str, int]:
        """Return distinct non-null counts for each column."""
        raise NotImplementedError

    @abstractmethod
    def get_column_statistics(
        self,
        table_name: str,
        columns: list[str] | None = None
    ) -> dict[str, dict[str, Any]]:
        """Return statistical metrics for supported columns."""
        raise NotImplementedError

    # ==========================================
    # Context Management
    # ==========================================

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close_connection()