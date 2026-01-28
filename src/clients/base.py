"""
Base Client - API 客户端基类
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime

import httpx

logger = logging.getLogger("ecis_test.clients")


class BaseClient:
    """API 客户端基类"""

    def __init__(
        self,
        base_url: str,
        timeout: float = 30.0,
        retries: int = 3,
        retry_delay: float = 1.0
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self.retry_delay = retry_delay
        self._client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()

    async def connect(self) -> None:
        """建立连接"""
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout
        )

    async def close(self) -> None:
        """关闭连接"""
        if self._client:
            await self._client.aclose()
            self._client = None

    async def _request(
        self,
        method: str,
        path: str,
        **kwargs
    ) -> httpx.Response:
        """发送请求（带重试）"""
        if not self._client:
            await self.connect()

        last_error = None
        for attempt in range(self.retries):
            try:
                response = await self._client.request(method, path, **kwargs)
                return response
            except Exception as e:
                last_error = e
                logger.warning(f"Request failed (attempt {attempt + 1}): {e}")
                if attempt < self.retries - 1:
                    await asyncio.sleep(self.retry_delay)

        raise last_error

    async def get(self, path: str, **kwargs) -> httpx.Response:
        """GET 请求"""
        return await self._request("GET", path, **kwargs)

    async def post(self, path: str, **kwargs) -> httpx.Response:
        """POST 请求"""
        return await self._request("POST", path, **kwargs)

    async def put(self, path: str, **kwargs) -> httpx.Response:
        """PUT 请求"""
        return await self._request("PUT", path, **kwargs)

    async def delete(self, path: str, **kwargs) -> httpx.Response:
        """DELETE 请求"""
        return await self._request("DELETE", path, **kwargs)

    async def health_check(self) -> bool:
        """健康检查"""
        try:
            response = await self.get("/health")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
