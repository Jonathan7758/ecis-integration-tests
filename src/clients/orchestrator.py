"""
Orchestrator Client - 编排器 API 客户端
"""

import logging
from typing import Dict, Any, Optional, List

from .base import BaseClient

logger = logging.getLogger("ecis_test.clients.orchestrator")


class OrchestratorClient(BaseClient):
    """编排器 API 客户端"""

    def __init__(self, base_url: str = "http://localhost:8200", **kwargs):
        super().__init__(base_url, **kwargs)

    # ===== 工作流操作 =====

    async def start_workflow(
        self,
        template_id: str,
        input_data: Dict[str, Any],
        workflow_id: str = None
    ) -> str:
        """
        启动工作流

        Args:
            template_id: 模板 ID
            input_data: 输入参数
            workflow_id: 可选的工作流 ID

        Returns:
            工作流实例 ID
        """
        payload = {
            "template_id": template_id,
            "input": input_data,
        }
        if workflow_id:
            payload["workflow_id"] = workflow_id

        response = await self.post("/api/v1/workflows/start", json=payload)
        response.raise_for_status()
        data = response.json()
        logger.info(f"Started workflow: {data.get('workflow_id')}")
        return data.get("workflow_id")

    async def get_workflow_status(self, workflow_id: str) -> Dict[str, Any]:
        """获取工作流状态"""
        response = await self.get(f"/api/v1/workflows/{workflow_id}")
        response.raise_for_status()
        return response.json()

    async def cancel_workflow(self, workflow_id: str, reason: str = "") -> bool:
        """取消工作流"""
        response = await self.post(
            f"/api/v1/workflows/{workflow_id}/cancel",
            json={"reason": reason}
        )
        return response.status_code == 200

    async def list_workflows(
        self,
        status: str = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """列出工作流"""
        params = {"limit": limit}
        if status:
            params["status"] = status
        response = await self.get("/api/v1/workflows", params=params)
        response.raise_for_status()
        return response.json().get("workflows", [])

    # ===== 模板操作 =====

    async def list_templates(self, category: str = None) -> List[Dict[str, Any]]:
        """列出模板"""
        params = {}
        if category:
            params["category"] = category
        response = await self.get("/api/v1/templates", params=params)
        response.raise_for_status()
        return response.json().get("templates", [])

    async def get_template(self, template_id: str) -> Dict[str, Any]:
        """获取模板详情"""
        response = await self.get(f"/api/v1/templates/{template_id}")
        response.raise_for_status()
        return response.json()

    async def validate_template_input(
        self,
        template_id: str,
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """验证模板输入"""
        response = await self.post(
            f"/api/v1/templates/{template_id}/validate",
            json={"input": input_data}
        )
        response.raise_for_status()
        return response.json()

    # ===== 任务操作 =====

    async def dispatch_task(
        self,
        capability: str,
        parameters: Dict[str, Any],
        priority: int = 3
    ) -> Dict[str, Any]:
        """分派任务"""
        response = await self.post(
            "/api/v1/tasks/dispatch",
            json={
                "capability": capability,
                "parameters": parameters,
                "priority": priority
            }
        )
        response.raise_for_status()
        return response.json()

    async def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """获取任务状态"""
        response = await self.get(f"/api/v1/tasks/{task_id}")
        response.raise_for_status()
        return response.json()

    async def complete_task(
        self,
        task_id: str,
        result: Dict[str, Any] = None,
        success: bool = True
    ) -> bool:
        """完成任务"""
        response = await self.post(
            f"/api/v1/tasks/{task_id}/complete",
            params={"success": str(success).lower()},
            json=result or {}
        )
        return response.status_code == 200

    # ===== Agent 操作 =====

    async def list_agents(self) -> List[Dict[str, Any]]:
        """列出所有 Agent"""
        response = await self.get("/api/v1/tasks/agents")
        response.raise_for_status()
        return response.json()

    async def get_available_agents(self, capability: str = None) -> List[Dict[str, Any]]:
        """获取可用 Agent"""
        params = {}
        if capability:
            params["capability"] = capability
        response = await self.get("/api/v1/tasks/agents/available", params=params)
        response.raise_for_status()
        return response.json()

    async def get_stats_overview(self) -> Dict[str, Any]:
        """获取统计概览"""
        response = await self.get("/api/v1/tasks/stats/overview")
        response.raise_for_status()
        return response.json()
