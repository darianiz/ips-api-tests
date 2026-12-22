from __future__ import annotations

import os
from collections.abc import Iterator

import pytest

from ips_api_client.pumps_client import PumpsApiClient


@pytest.fixture(scope="session")
def base_url() -> str:
    return os.getenv("PUMPS_API_BASE_URL", "http://localhost:8000")


@pytest.fixture
def pumps_client(base_url: str) -> Iterator[PumpsApiClient]:
    client = PumpsApiClient(base_url=base_url)
    try:
        yield client
    finally:
        client.close()


@pytest.fixture
def sample_pump_id() -> str:
    return os.getenv("PUMPS_TEST_ID", "pump-1")
