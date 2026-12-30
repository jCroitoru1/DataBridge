
from abc import ABC, abstractmethod
from collections.abc import Iterator
from typing import Self
import polars as pl
from .models import ColumnMetadata, TableReference

class BaseConnector():
    @property
    @abstractmethod
    def dialect(self)->:
        """ Returns the SQLglot dialect"""
    @abstractmethod
    def connect(self)->None:
        """Establish Database connection"""
    @abstractmethod
    def disconnect(self)->None:
        """Disconnect database Connection"""
    @abstractmethod
    def table_schema(self)->None:
        """List table schema's"""
    @abstractmethod
    def fetch_dataframe(self,query:str)->pl.DataFrame:
        """Creates Dataframe out of query"""
    @abstractmethod 
    def test_connection(self)->boolean:
        """Test Database Connection"""
    @abstractmethod
    def get_batches(self,query:str,batch_size=10,000):
        """ Get Batches of Data from the Database """
     @abstractmethod
    def list_tables(
        self,
        schema: str | None = None,
    ) -> list[TableReference]:
        """Discover available tables."""
    def get_primary_keys(
        self,
        table: TableReference,
    ) -> list[str] | None:
        """Return declared primary keys, if available."""
        return None

    def __enter__(self) -> Self:
        self.connect()
        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ) -> None:
        self.disconnect()
