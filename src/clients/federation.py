"""
Federation Client - Federation Gateway API 客户端
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

from .base import BaseClient

logger = logging.getLogger("ecis_test.clients.federation")


class FederationClient(BaseClient):
    """Federation Gateway API 客户端"""

    def __init__(self, base_url: str = "http://localhost:8100", **kwargs):
        super().__init__(base_url, **kwargs)
        self._event_buffer: List[Dict[str, Any]] = []

    # ===== 系统注册 =====

    async def register_system(
        self,
        system_id: str,
        system_type: str,
        display_name: str,
        capabilities: List[str] = None
    ) -> Dict[str, Any]:
        """注册系统"""
        response = await self.post(
            "/api/v1/systems/register",
            json={
                "system_id": system_id,
                "system_type": system_type,
                "display_name": display_name,
                "capabilities": capabilities or []
            }
        )
        response.raise_for_status()
        return response.json()

    async def list_systems(self) -> List[Dict[str, Any]]:
        """列出已注册系统"""
        response = await self.get("/api/v1/systems")
        response.raise_for_status()
        return response.json().get("systems", [])

    async def get_system_status(self, system_id: str) -> Dict[str, Any]:
        """获取系统状态"""
        response = await self.get(f"/api/v1/systems/{system_id}")
        response.raise_for_status()
        return response.json()

    # ===== Agent 注册 =====

    async def register_agent(
        self,
        agent_id: str,
        agent_type: str,
        system_id: str,
        capabilities: List[str]
    ) -> Dict[str, Any]:
        """注册 Agent"""
        response = await self.post(
            "/api/v1/agents/register",
            json={
                "agent_id": agent_id,
                "agent_type": agent_type,
                "system_id": system_id,
                "capabilities": capabilities
            }
        )
        response.raise_for_status()
        return response.json()

    async def list_agents(self, system_id: str = None) -> List[Dict[str, Any]]:
        """列出 Agent"""
        params = {}
        if system_id:
            params["system_id"] = system_id
        response = await self.get("/api/v1/agents", params=params)
        response.raise_for_status()
        return response.json().get("agents", [])

    async def get_agent_status(self, agent_id: str) -> Dict[str, Any]:
        """获取 Agent 状态"""
        response = await self.get(f"/api/v1/agents/{agent_id}")
        response.raise_for_status()
        return response.json()

    async def update_agent_status(
        self,
        agent_id: str,
        status: str,
        current_task: str = None
    ) -> bool:
        """更新 Agent 状态"""
        response = await self.put(
            f"/api/v1/agents/{agent_id}/status",
            json={
                "status": status,
                "current_task": current_task
            }
        )
        return response.status_code == 200

    # ===== 能力查询 =====

    async def find_agents_by_capability(
        self,
        capability: str,
        status: str = "ready"
    ) -> List[Dict[str, Any]]:
        """按能力查找 Agent"""
        response = await self.get(
            "/api/v1/capabilities/agents",
            params={"capability": capability, "status": status}
        )
        response.raise_for_status()
        return response.json().get("agents", [])

    async def list_capabilities(self) -> List[Dict[str, Any]]:
        """列出所有能力"""
        response = await self.get("/api/v1/capabilities")
        response.raise_for_status()
        return response.json().get("capabilities", [])

    # ===== 事件 =====

    async def publish_event(
        self,
        event_type: str,
        payload: Dict[str, Any],
        source: str = "test"
    ) -> bool:
        """发布事件"""
        response = await self.post(
            "/api/v1/events",
            json={
                "event_type": event_type,
                "payload": payload,
                "source": source,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
        return response.status_code in [200, 201, 202]

    async def get_events(
        self,
        event_type: str = None,
        since: datetime = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """获取事件"""
        params = {"limit": limit}
        if event_type:
            params["event_type"] = event_type
        if since:
            params["since"] = since.isoformat()
        response = await self.get("/api/v1/events", params=params)
        response.raise_for_status()
        return response.json().get("events", [])

    async def wait_for_event(
        self,
        event_type: str,
        timeout: int = 30,
        poll_interval: float = 0.5
    ) -> Optional[Dict[str, Any]]:
        """
        等待特定类型的事件

        Args:
            event_type: 事件类型
            timeout: 超时时间（秒）
            poll_interval: 轮询间隔（秒）

        Returns:
            事件数据，如果超时返回 None
        """
        start_time = datetime.utcnow()
        while True:
            events = await self.get_events(event_type=event_type, since=start_time)
            if events:
                return events[0]

            elapsed = (datetime.utcnow() - start_time).total_seconds()
            if elapsed >= timeout:
                logger.warning(f"Timeout waiting for event: {event_type}")
                return None

            await asyncio.sleep(poll_interval)

    # ===== 任务路由 =====

    async def route_task(
        self,
        capability: str,
        parameters: Dict[str, Any],
        source_system: str
    ) -> Dict[str, Any]:
        """路由任务到合适的 Agent"""
        response = await self.post(
            "/api/v1/tasks/route",
            json={
                "capability": capability,
                "parameters": parameters,
                "source_system": source_system
            }
        )
        response.raise_for_status()
        return response.json()
