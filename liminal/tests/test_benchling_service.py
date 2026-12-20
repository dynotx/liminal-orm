from collections.abc import Iterator
from types import SimpleNamespace
from typing import cast
from unittest.mock import patch

import pytest
from benchling_api_client.v2.benchling_client import BenchlingApiClient

from liminal.connection.benchling_connection import BenchlingConnection
from liminal.connection.benchling_service import (
    BenchlingService,
    _resolve_warehouse_url,
)

# The Benchling SDK defaults the per-request HTTP timeout to 10 seconds.
SDK_DEFAULT_TIMEOUT_SECONDS = 10


def _connection() -> BenchlingConnection:
    return BenchlingConnection(
        tenant_name="test-tenant",
        api_client_id="test-id",
        api_client_secret="test-secret",
    )


@pytest.fixture(autouse=True)
def _single_registry_tenant() -> Iterator[None]:
    """BenchlingService lists the tenant's registries on init, so serve one instead of calling Benchling."""
    page = SimpleNamespace(
        parsed={
            "items": [{"id": "src_main", "name": "Main", "owner": {"id": "ent_main"}}]
        }
    )
    with patch("liminal.utils.rate_limited_get_v3", return_value=page):
        yield


class TestBenchlingServiceClientDecorator:
    def test_default_timeout_is_sdk_default(self) -> None:
        service = BenchlingService(_connection(), use_db=False)
        assert service._client.get_timeout() == SDK_DEFAULT_TIMEOUT_SECONDS

    def test_client_decorator_is_forwarded_to_sdk(self) -> None:
        def raise_timeout(client: BenchlingApiClient) -> BenchlingApiClient:
            # with_timeout is typed to return the base Client but preserves the subclass.
            return cast(BenchlingApiClient, client.with_timeout(60))

        service = BenchlingService(
            _connection(), use_db=False, client_decorator=raise_timeout
        )

        assert service._client.get_timeout() == 60


class TestResolveWarehouseUrl:
    def test_defaults_bare_postgresql_to_psycopg2(self) -> None:
        url = _resolve_warehouse_url("postgresql://user:pass@host:5432/warehouse")
        assert url.drivername == "postgresql+psycopg2"
        assert url.host == "host"
        assert url.database == "warehouse"

    def test_defaults_bare_postgres_to_psycopg2(self) -> None:
        url = _resolve_warehouse_url("postgres://user:pass@host:5432/warehouse")
        assert url.drivername == "postgresql+psycopg2"

    def test_preserves_explicit_driver(self) -> None:
        url = _resolve_warehouse_url(
            "postgresql+psycopg://user:pass@host:5432/warehouse"
        )
        assert url.drivername == "postgresql+psycopg"
