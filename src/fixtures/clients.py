"""
Test Fixtures - 测试 Fixtures
"""

import pytest
import pytest_asyncio
import os
from typing import AsyncGenerator

from src.clients.base import BaseClient
from src.clients.orchestrator import OrchestratorClient
from src.clients.federation import FederationClient


# ===== 配置 =====

def get_service_url(service: str) -> str:
    """获取服务 URL"""
    urls = {
        "federation": os.getenv("FEDERATION_URL", "http://localhost:8100"),
        "orchestrator": os.getenv("ORCHESTRATOR_URL", "http://localhost:8200"),
        "service_robot": os.getenv("SERVICE_ROBOT_URL", "http://localhost:8300"),
        "property_facility": os.getenv("PROPERTY_FACILITY_URL", "http://localhost:8400"),
        "human_agent": os.getenv("HUMAN_AGENT_URL", "http://localhost:8500"),
    }
    return urls.get(service, f"http://localhost:8000")


# ===== Fixtures =====

@pytest_asyncio.fixture
async def federation_client() -> AsyncGenerator[FederationClient, None]:
    """Federation 客户端 fixture"""
    client = FederationClient(base_url=get_service_url("federation"))
    await client.connect()
    yield client
    await client.close()


@pytest_asyncio.fixture
async def orchestrator_client() -> AsyncGenerator[OrchestratorClient, None]:
    """Orchestrator 客户端 fixture"""
    client = OrchestratorClient(base_url=get_service_url("orchestrator"))
    await client.connect()
    yield client
    await client.close()


@pytest_asyncio.fixture
async def service_robot_client() -> AsyncGenerator[BaseClient, None]:
    """Service Robot 客户端 fixture"""
    client = BaseClient(base_url=get_service_url("service_robot"))
    await client.connect()
    yield client
    await client.close()


@pytest_asyncio.fixture
async def property_facility_client() -> AsyncGenerator[BaseClient, None]:
    """Property Facility 客户端 fixture"""
    client = BaseClient(base_url=get_service_url("property_facility"))
    await client.connect()
    yield client
    await client.close()


@pytest_asyncio.fixture
async def human_agent_client() -> AsyncGenerator[BaseClient, None]:
    """Human Agent 客户端 fixture"""
    client = BaseClient(base_url=get_service_url("human_agent"))
    await client.connect()
    yield client
    await client.close()


@pytest_asyncio.fixture
async def all_clients(
    federation_client,
    orchestrator_client,
    service_robot_client,
    property_facility_client,
    human_agent_client
):
    """所有客户端 fixture"""
    return {
        "federation": federation_client,
        "orchestrator": orchestrator_client,
        "service_robot": service_robot_client,
        "property_facility": property_facility_client,
        "human_agent": human_agent_client,
    }
