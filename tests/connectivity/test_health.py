"""
Connectivity Tests - 系统连通性测试
"""

import pytest


class TestHealthChecks:
    """健康检查测试 (CON-001 ~ CON-005)"""

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_federation_health(self, federation_client):
        """CON-001: Federation 健康检查"""
        is_healthy = await federation_client.health_check()
        assert is_healthy, "Federation service is not healthy"

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_orchestrator_health(self, orchestrator_client):
        """CON-004: Orchestrator 健康检查"""
        is_healthy = await orchestrator_client.health_check()
        assert is_healthy, "Orchestrator service is not healthy"

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_service_robot_health(self, service_robot_client):
        """CON-002: Service Robot 健康检查"""
        is_healthy = await service_robot_client.health_check()
        assert is_healthy, "Service Robot service is not healthy"

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_property_facility_health(self, property_facility_client):
        """CON-003: Property Facility 健康检查"""
        is_healthy = await property_facility_client.health_check()
        assert is_healthy, "Property Facility service is not healthy"

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_human_agent_health(self, human_agent_client):
        """Human Agent 健康检查"""
        is_healthy = await human_agent_client.health_check()
        assert is_healthy, "Human Agent service is not healthy"

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_all_services_healthy(self, all_clients):
        """检查所有服务健康状态"""
        results = {}
        for name, client in all_clients.items():
            results[name] = await client.health_check()

        unhealthy = [name for name, healthy in results.items() if not healthy]
        assert not unhealthy, f"Unhealthy services: {unhealthy}"


class TestServiceConnectivity:
    """服务连通性测试"""

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_federation_list_systems(self, federation_client):
        """测试 Federation 列出系统"""
        systems = await federation_client.list_systems()
        # 可能为空列表，但不应该报错
        assert isinstance(systems, list)

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_orchestrator_list_templates(self, orchestrator_client):
        """测试 Orchestrator 列出模板"""
        templates = await orchestrator_client.list_templates()
        assert isinstance(templates, list)
        # 应该有预定义的模板
        if templates:
            assert "template_id" in templates[0]

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_orchestrator_list_agents(self, orchestrator_client):
        """测试 Orchestrator 列出 Agent"""
        agents = await orchestrator_client.list_agents()
        assert isinstance(agents, list)
