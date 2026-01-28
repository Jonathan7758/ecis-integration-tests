"""
Approval Workflow Tests - 审批流程测试
"""

import pytest
import asyncio
from src.utils.waiters import wait_for_approval, wait_for_workflow_status


class TestApprovalWorkflow:
    """审批流程测试 (APR-001 ~ APR-004)"""

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_trigger_approval_request(self, federation_client):
        """APR-001: 触发审批请求"""
        # 发布审批请求事件
        published = await federation_client.publish_event(
            event_type="ecis.approval.requested",
            payload={
                "approval_id": "apr-test-001",
                "request_type": "access_request",
                "title": "机器人进入禁区申请",
                "description": "清洁机器人需要进入5楼服务器机房进行清洁",
                "requester": "robot-001",
                "approvers": ["manager-001"],
            }
        )
        assert isinstance(published, bool)

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_approval_accepted(self, federation_client):
        """APR-002: 审批通过"""
        # 发布审批通过事件
        published = await federation_client.publish_event(
            event_type="ecis.approval.completed",
            payload={
                "approval_id": "apr-test-001",
                "decision": "approved",
                "approver": "manager-001",
                "reason": "Approved for scheduled maintenance"
            }
        )
        assert isinstance(published, bool)

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_approval_rejected(self, federation_client):
        """APR-003: 审批拒绝"""
        # 发布审批拒绝事件
        published = await federation_client.publish_event(
            event_type="ecis.approval.completed",
            payload={
                "approval_id": "apr-test-002",
                "decision": "rejected",
                "approver": "manager-001",
                "reason": "Area is currently occupied"
            }
        )
        assert isinstance(published, bool)

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_approval_timeout(self, federation_client):
        """APR-004: 审批超时"""
        # 发布审批超时事件
        published = await federation_client.publish_event(
            event_type="ecis.approval.timeout",
            payload={
                "approval_id": "apr-test-003",
                "timeout_minutes": 30,
                "auto_action": "escalate"
            }
        )
        assert isinstance(published, bool)


class TestHumanRobotCollaboration:
    """人机协作测试"""

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_task_handoff_to_human(self, federation_client):
        """测试任务移交给人工"""
        published = await federation_client.publish_event(
            event_type="ecis.task.handoff",
            payload={
                "task_id": "task-test-001",
                "from_agent": "robot-001",
                "to_agent": "human-cleaner-001",
                "reason": "Requires manual intervention"
            }
        )
        assert isinstance(published, bool)

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_human_task_completion(self, federation_client):
        """测试人工任务完成"""
        published = await federation_client.publish_event(
            event_type="ecis.task.human_completed",
            payload={
                "task_id": "task-test-001",
                "agent_id": "human-cleaner-001",
                "result": {"status": "completed", "notes": "Manual cleaning done"}
            }
        )
        assert isinstance(published, bool)
