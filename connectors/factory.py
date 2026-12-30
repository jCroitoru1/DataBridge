
from importlib import import_module
from typing import Any

from .base import BaseConnector


class ConnectorFactory:

    _registry: dict[str, tuple[str, str]] = {
        "sql_server": (".sql_server", "SQLServerConnector"),
        "postgres": (".postgres", "PostgresConnector"),
        "databricks": (".databricks", "DatabricksConnector"),
        "snowflake": (".snowflake", "SnowflakeConnector"),
        "redshift": (".redshift", "RedshiftConnector"),
        "duckdb": (".duckdb", "DuckDBConnector"),
    }

    @classmethod
    def register(
        cls,
        name: str,
        module: str,
        class_name: str,
    ) -> None:
        """Register a database connector."""

        name = name.strip().lower()

        if name in cls._registry:
            raise ValueError(
                f"Connector '{name}' is already registered."
            )

        cls._registry[name] = (module, class_name)

    @classmethod
    def create(
        cls,
        name: str,
        **kwargs: Any,
    ) -> BaseConnector:
        """Instantiate a registered database connector."""

        name = name.strip().lower()

        if name not in cls._registry:
            raise ValueError(
                f"Unsupported connector: {name}. "
                f"Supported connectors: "
                f"{cls.available_connectors()}"
            )

        module_name, class_name = cls._registry[name]

        module = import_module(
            module_name,
            package=__package__,
        )

        connector_class = getattr(module, class_name)

        if not isinstance(connector_class, type) or not issubclass(
            connector_class, BaseConnector
        ):
            raise TypeError(
                f"{class_name} must inherit from BaseConnector."
            )

        return connector_class(**kwargs)

    @classmethod
    def available_connectors(cls) -> list[str]:
        """Return all registered connector names."""

        return sorted(cls._registry)

    @classmethod
    def is_registered(cls, name: str) -> bool:
        """Check whether a connector is registered."""

        return name.strip().lower() in cls._registry
