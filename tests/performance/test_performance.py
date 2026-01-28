"""
Performance Tests - 性能测试
测试用例: PRF-001 ~ PRF-004
"""

import asyncio
import logging
import time
from typing import List, Dict, Any
from statistics import mean, stdev

import pytest

from src.clients.orchestrator import OrchestratorClient
from src.clients.federation import FederationClient

logger = logging.getLogger("ecis_test.performance")


@pytest.mark.performance
class TestApiLatency:
    """API 延迟测试 (PRF-001)"""

    @pytest.mark.asyncio
    async def test_health_check_latency(self, all_clients):
        """PRF-001: 健康检查 API 延迟测试"""
        results = {}
        
        for name, client in all_clients.items():
            latencies = []
            for _ in range(10):
                start = time.perf_counter()
                await client.health_check()
                latency = (time.perf_counter() - start) * 1000
                latencies.append(latency)
            
            results[name] = {
                "min": min(latencies),
                "max": max(latencies),
                "mean": mean(latencies),
            }
            assert mean(latencies) < 100, f"{name} health check too slow"
        
        logger.info(f"Health check latency results: {results}")

    @pytest.mark.asyncio
    async def test_workflow_api_latency(self, orchestrator_client: OrchestratorClient):
        """PRF-001: 工作流 API 延迟测试"""
        latencies = []
        
        for _ in range(5):
            start = time.perf_counter()
            await orchestrator_client.list_templates()
            latency = (time.perf_counter() - start) * 1000
            latencies.append(latency)
        
        avg_latency = mean(latencies)
        assert avg_latency < 200, f"List templates too slow: {avg_latency:.2f}ms"


@pytest.mark.performance
class TestConcurrentLoad:
    """并发负载测试 (PRF-002)"""

    @pytest.mark.asyncio
    async def test_concurrent_health_checks(self, all_clients):
        """PRF-002: 并发健康检查测试"""
        async def check_health(name: str, client):
            start = time.perf_counter()
            result = await client.health_check()
            latency = (time.perf_counter() - start) * 1000
            return name, result, latency
        
        tasks = [check_health(name, client) for name, client in all_clients.items()]
        results = await asyncio.gather(*tasks)
        
        for name, success, latency in results:
            assert success, f"{name} health check failed"

    @pytest.mark.asyncio
    async def test_concurrent_workflow_requests(self, orchestrator_client: OrchestratorClient):
        """PRF-002: 并发工作流请求测试"""
        concurrent_count = 10
        
        async def list_workflows():
            start = time.perf_counter()
            await orchestrator_client.list_workflows(limit=10)
            return (time.perf_counter() - start) * 1000
        
        tasks = [list_workflows() for _ in range(concurrent_count)]
        latencies = await asyncio.gather(*tasks)
        
        avg_latency = mean(latencies)
        assert avg_latency < 500, f"Concurrent requests too slow: {avg_latency:.2f}ms"


@pytest.mark.performance
class TestTaskThroughput:
    """任务吞吐量测试 (PRF-003)"""

    @pytest.mark.asyncio
    async def test_task_dispatch_throughput(self, orchestrator_client: OrchestratorClient):
        """PRF-003: 任务分派吞吐量测试"""
        task_count = 20
        start = time.perf_counter()
        
        tasks = []
        for i in range(task_count):
            task = orchestrator_client.dispatch_task(
                capability="cleaning.floor",
                parameters={"area_id": f"test-area-{i}"},
                priority=3
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        elapsed = time.perf_counter() - start
        successful = sum(1 for r in results if not isinstance(r, Exception))
        throughput = successful / elapsed if elapsed > 0 else 0
        
        logger.info(f"Task dispatch throughput: {throughput:.2f} tasks/s")
        assert throughput >= 5, f"Throughput too low: {throughput:.2f} tasks/s"


@pytest.mark.performance
class TestEndToEndPerformance:
    """端到端性能测试 (PRF-004)"""

    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_simple_workflow_performance(self, orchestrator_client: OrchestratorClient):
        """PRF-004: 简单工作流端到端性能测试"""
        from src.utils.waiters import wait_for_workflow_status
        
        iterations = 3
        durations = []
        
        for i in range(iterations):
            start = time.perf_counter()
            
            workflow_id = await orchestrator_client.start_workflow(
                template_id="simple-test",
                input_data={"test_id": f"perf-{i}"}
            )
            
            try:
                await wait_for_workflow_status(
                    orchestrator_client,
                    workflow_id,
                    expected_status="completed",
                    timeout=60
                )
                duration = time.perf_counter() - start
                durations.append(duration)
            except TimeoutError:
                logger.warning(f"Workflow {i+1} timed out")
        
        if durations:
            avg_duration = mean(durations)
            assert avg_duration < 30, f"Workflow too slow: {avg_duration:.2f}s"
