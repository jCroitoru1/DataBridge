
from collections.abc import Iterator

import duckdb
import polars as pl

from .base import BaseConnector
from .models import ColumnMetadata, TableReference


class DuckDBConnector(BaseConnector):

    def __init__(
        self,
        database: str = ":memory:",
        read_only: bool = False,
    ):
        self.database = database
        self.read_only = read_only
        self._connection = None

    @property
    def dialect(self) -> str:
        return "duckdb"

    @property
    def connection(self):
        if self._connection is None:
            raise ConnectionError(
                "Database connection has not been established."
            )
        return self._connection

    def connect(self) -> None:
        if self._connection is None:
            self._connection = duckdb.connect(
                database=self.database,
                read_only=self.read_only,
            )

    def disconnect(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def test_connection(self) -> bool:
        try:
            self.connection.execute("SELECT 1")
            return True
        except (duckdb.Error, ConnectionError):
            return False

    def fetch_dataframe(
        self,
        query: str,
    ) -> pl.DataFrame:
        return self.connection.execute(query).pl()

    def fetch_batches(
        self,
        query: str,
        batch_size: int = 10_000,
    ) -> Iterator[pl.DataFrame]:

        reader = self.connection.execute(
            query
        ).fetch_record_batch(batch_size)

        for batch in reader:
            yield pl.from_arrow(batch)

    def get_schema(
        self,
        table: TableReference,
    ) -> list[ColumnMetadata]:

        rows = self.connection.execute(
            """
            SELECT
                column_name,
                data_type,
                is_nullable,
                ordinal_position,
                numeric_precision,
                numeric_scale
            FROM information_schema.columns
            WHERE table_name = ?
              AND table_schema = ?
              AND table_catalog = COALESCE(
                  ?, current_database()
              )
            ORDER BY ordinal_position
            """,
            [
                table.name,
                table.schema or "main",
                table.catalog,
            ],
        ).fetchall()

        return [
            ColumnMetadata(
                name=row[0],
                data_type=row[1],
                nullable=row[2] == "YES",
                ordinal_position=row[3],
                precision=row[4],
                scale=row[5],
            )
            for row in rows
        ]

    def list_tables(
        self,
        schema: str | None = None,
    ) -> list[TableReference]:

        rows = self.connection.execute(
            """
            SELECT
                table_name,
                table_schema,
                table_catalog
            FROM information_schema.tables
            WHERE table_schema = COALESCE(
                ?, current_schema()
            )
            AND table_catalog = current_database()
            """,
            [schema],
        ).fetchall()

        return [
            TableReference(
                name=row[0],
                schema=row[1],
                catalog=row[2],
            )
            for row in rows
        ]
