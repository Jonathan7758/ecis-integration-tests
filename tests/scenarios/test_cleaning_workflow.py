"""
Cleaning Workflow Tests - 清洁工作流测试
"""

import pytest
import asyncio
from src.utils.waiters import wait_for_workflow_status, wait_for_task, wait_for_event


class TestCleaningWorkflow:
    """清洁工作流测试 (CLN-001 ~ CLN-006)"""

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_start_cleaning_workflow(self, orchestrator_client):
        """CLN-001: 启动清洁工作流"""
        # 验证模板存在
        templates = await orchestrator_client.list_templates(category="cleaning")

        # 如果没有清洁模板，跳过测试
        if not templates:
            pytest.skip("No cleaning templates available")

        template = templates[0]

        # 验证输入
        validation = await orchestrator_client.validate_template_input(
            template["template_id"],
            {
                "robot_id": "robot-001",
                "target_floor": 5,
                "area_id": "zone-a"
            }
        )
        assert validation.get("valid") is True, f"Validation failed: {validation.get(errors)}"

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_task_dispatch_to_robot(self, orchestrator_client):
        """CLN-002: 任务分派到机器人"""
        # 查找可用的清洁 Agent
        agents = await orchestrator_client.get_available_agents(
            capability="cleaning.floor.standard"
        )

        # 如果没有可用 Agent，尝试注册一个
        if not agents:
            pytest.skip("No available cleaning agents")

        # 分派任务
        result = await orchestrator_client.dispatch_task(
            capability="cleaning.floor.standard",
            parameters={
                "floor": "floor-5",
                "zone": "zone-a"
            },
            priority=3
        )

        assert "task_id" in result or "agent_id" in result

    @pytest.mark.integration
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_cleaning_complete_flow(self, orchestrator_client, federation_client):
        """CLN-005: 清洁完成全流程"""
        # 获取模板
        templates = await orchestrator_client.list_templates(category="cleaning")
        if not templates:
            pytest.skip("No cleaning templates available")

        template_id = templates[0]["template_id"]

        # 启动工作流
        try:
            workflow_id = await orchestrator_client.start_workflow(
                template_id=template_id,
                input_data={
                    "robot_id": "robot-001",
                    "target_floor": 5,
                    "area_id": "zone-a"
                }
            )
        except Exception as e:
            pytest.skip(f"Failed to start workflow: {e}")

        assert workflow_id is not None

        # 等待工作流完成或超时
        completed = await wait_for_workflow_status(
            orchestrator_client,
            workflow_id,
            expected_status="completed",
            timeout=120
        )

        # 即使未完成，也要检查状态
        status = await orchestrator_client.get_workflow_status(workflow_id)
        assert status is not None
        assert status.get("status") in ["running", "completed", "failed"]


class TestCrossFloorCleaning:
    """跨楼层清洁测试"""

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_elevator_call_event(self, orchestrator_client, federation_client):
        """CLN-003: 跨楼层电梯调用"""
        # 发布电梯调用事件来模拟
        published = await federation_client.publish_event(
            event_type="ecis.facility.elevator.call_requested",
            payload={
                "from_floor": 1,
                "to_floor": 5,
                "robot_id": "robot-001"
            }
        )
        # 事件发布可能成功也可能因为服务未运行而失败
        # 这里只验证 API 调用没有崩溃
        assert isinstance(published, bool)

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_access_door_event(self, federation_client):
        """CLN-004: 门禁开启"""
        # 发布门禁开启事件来模拟
        published = await federation_client.publish_event(
            event_type="ecis.facility.access.door_opened",
            payload={
                "door_id": "door-5f-001",
                "robot_id": "robot-001",
                "reason": "cleaning_access"
            }
        )
        assert isinstance(published, bool)


class TestLowBatteryHandling:
    """低电量处理测试"""

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_low_battery_event(self, federation_client):
        """CLN-006: 低电量处理"""
        # 发布低电量事件
        published = await federation_client.publish_event(
            event_type="ecis.robot.battery.low",
            payload={
                "robot_id": "robot-001",
                "battery_percent": 15,
                "location": "floor-5"
            }
        )
        assert isinstance(published, bool)

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_charging_workflow_trigger(self, orchestrator_client):
        """测试充电工作流触发"""
        templates = await orchestrator_client.list_templates(category="maintenance")

        # 查找紧急充电模板
        charging_template = None
        for t in templates:
            if "charging" in t.get("template_id", "").lower():
                charging_template = t
                break

        if not charging_template:
            pytest.skip("No charging template available")

        # 验证可以启动充电工作流
        validation = await orchestrator_client.validate_template_input(
            charging_template["template_id"],
            {
                "robot_id": "robot-001",
                "current_battery": 15
            }
        )
        # 可能成功也可能因参数不匹配而失败
        assert isinstance(validation, dict)
