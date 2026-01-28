"""
Waiters - 等待工具
"""

import asyncio
import logging
from typing import Any, Callable, Optional, TypeVar
from datetime import datetime

logger = logging.getLogger("ecis_test.utils.waiters")

T = TypeVar("T")


async def wait_for(
    condition: Callable[[], Any],
    timeout: int = 30,
    poll_interval: float = 0.5,
    error_message: str = "Condition not met"
) -> Any:
    """
    等待条件满足

    Args:
        condition: 条件函数，返回 truthy 值表示满足
        timeout: 超时时间（秒）
        poll_interval: 轮询间隔（秒）
        error_message: 超时错误信息

    Returns:
        条件函数的返回值

    Raises:
        TimeoutError: 超时
    """
    start_time = datetime.utcnow()
    while True:
        try:
            result = await condition() if asyncio.iscoroutinefunction(condition) else condition()
            if result:
                return result
        except Exception as e:
            logger.debug(f"Condition check failed: {e}")

        elapsed = (datetime.utcnow() - start_time).total_seconds()
        if elapsed >= timeout:
            raise TimeoutError(f"{error_message} (timeout: {timeout}s)")

        await asyncio.sleep(poll_interval)


async def wait_for_task(
    client,
    robot_id: str = None,
    task_id: str = None,
    timeout: int = 30
) -> Optional[dict]:
    """
    等待任务分派

    Args:
        client: Federation 或 Orchestrator 客户端
        robot_id: 机器人 ID
        task_id: 任务 ID
        timeout: 超时时间

    Returns:
        任务数据
    """
    async def check_task():
        if hasattr(client, "get_agent_status"):
            # Federation client
            if robot_id:
                status = await client.get_agent_status(robot_id)
                if status.get("current_task"):
                    return status
        elif hasattr(client, "get_task_status"):
            # Orchestrator client
            if task_id:
                status = await client.get_task_status(task_id)
                if status.get("status") in ["assigned", "running"]:
                    return status
        return None

    try:
        return await wait_for(check_task, timeout=timeout)
    except TimeoutError:
        logger.warning(f"Timeout waiting for task (robot_id={robot_id}, task_id={task_id})")
        return None


async def wait_for_workflow_status(
    client,
    workflow_id: str,
    expected_status: str,
    timeout: int = 60
) -> bool:
    """
    等待工作流达到指定状态

    Args:
        client: Orchestrator 客户端
        workflow_id: 工作流 ID
        expected_status: 期望状态
        timeout: 超时时间

    Returns:
        是否达到期望状态
    """
    async def check_status():
        status = await client.get_workflow_status(workflow_id)
        current = status.get("status")
        logger.debug(f"Workflow {workflow_id} status: {current}")
        if current == expected_status:
            return status
        if current in ["failed", "cancelled", "terminated"]:
            raise Exception(f"Workflow ended with status: {current}")
        return None

    try:
        result = await wait_for(
            check_status,
            timeout=timeout,
            error_message=f"Workflow {workflow_id} did not reach status {expected_status}"
        )
        return result is not None
    except TimeoutError:
        return False
    except Exception as e:
        logger.error(f"Error waiting for workflow: {e}")
        return False


async def wait_for_event(
    client,
    event_type: str,
    timeout: int = 30,
    filter_fn: Callable[[dict], bool] = None
) -> Optional[dict]:
    """
    等待事件

    Args:
        client: Federation 客户端
        event_type: 事件类型
        timeout: 超时时间
        filter_fn: 可选的过滤函数

    Returns:
        事件数据
    """
    if hasattr(client, "wait_for_event"):
        event = await client.wait_for_event(event_type, timeout=timeout)
        if event and filter_fn:
            if not filter_fn(event):
                return None
        return event
    return None


async def wait_for_approval(
    client,
    workflow_id: str = None,
    timeout: int = 30
) -> Optional[dict]:
    """
    等待审批请求

    Args:
        client: Human Agent 客户端
        workflow_id: 可选的工作流 ID 过滤
        timeout: 超时时间

    Returns:
        审批请求数据
    """
    async def check_approval():
        if hasattr(client, "list_pending_approvals"):
            approvals = await client.list_pending_approvals()
            if approvals:
                if workflow_id:
                    for a in approvals:
                        if a.get("workflow_id") == workflow_id:
                            return a
                else:
                    return approvals[0]
        return None

    try:
        return await wait_for(check_approval, timeout=timeout)
    except TimeoutError:
        logger.warning(f"Timeout waiting for approval (workflow_id={workflow_id})")
        return None
