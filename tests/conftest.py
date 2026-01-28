"""
Pytest Configuration - 测试配置
"""

import pytest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Import fixtures
from src.fixtures.clients import (
    federation_client,
    orchestrator_client,
    service_robot_client,
    property_facility_client,
    human_agent_client,
    all_clients,
)

# Configure pytest-asyncio
pytest_plugins = ["pytest_asyncio"]


def pytest_configure(config):
    """配置 pytest markers"""
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "performance: mark test as performance test")
    config.addinivalue_line("markers", "slow: mark test as slow")


@pytest.fixture(scope="session")
def event_loop_policy():
    """使用默认事件循环策略"""
    import asyncio
    return asyncio.DefaultEventLoopPolicy()
