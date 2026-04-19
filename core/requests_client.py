import asyncio
import random
from typing import Optional, List, Any

from curl_cffi.requests import AsyncSession

from constants import HEADERS
from core.models import ResponseData


class AsyncHttpClient:
    def __init__(
        self,
        proxies: Optional[List[str]] = None,
        timeout: int = 30,
        max_retries: int = 3,
        min_delay: float = 0.5,
        max_delay: float = 2.0,
        retry_statuses: Optional[List[int]] = None,
        max_concurrency: int = 10,
        impersonate: str = "chrome"
    ):
        self.proxies = proxies or []
        self.timeout = timeout
        self.max_retries = max_retries
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.retry_statuses = retry_statuses or [403, 429, 500, 502, 503, 504]
        self.impersonate = impersonate

        self.semaphore = asyncio.Semaphore(max_concurrency)

        self.session: Optional[AsyncSession] = None

    async def __aenter__(self):
        self.session = AsyncSession(
            timeout=self.timeout,
            impersonate=self.impersonate
        )
        return self

    async def __aexit__(self, exc_type, exc, tb):
        if self.session:
            await self.session.close()

    def _get_proxy(self) -> Optional[str]:
        return random.choice(self.proxies) if self.proxies else None

    async def _sleep(self):
        await asyncio.sleep(random.uniform(self.min_delay, self.max_delay))

    async def request(
        self,
        url: str,
        method: str = "GET",
        headers: Optional[dict] = None,
        proxy: Optional[str] = None,
        **kwargs: Any,
    ):
        async with self.semaphore:
            if not self.session:
                raise RuntimeError("Client must be used inside 'async with'")

            last_exc = None

            for attempt in range(1, self.max_retries + 1):

                try:
                    response = await self.session.request(
                        method=method,
                        url=url,
                        headers=headers or HEADERS,
                        proxy=proxy or self._get_proxy(),
                        **kwargs,
                    )

                    if response is None:
                        raise RuntimeError("Empty response")

                    if response.status_code in self.retry_statuses:
                        raise RuntimeError(f"Bad status: {response.status_code}")

                    return response

                except Exception as e:
                    last_exc = e

                    if attempt == self.max_retries:
                        break

                    await self._sleep()

            raise last_exc

    async def get(self, url: str, **kwargs) -> ResponseData:
        response = await self.request(url, "GET", **kwargs)

        return ResponseData(
            url=url,
            html=response.text if response else ""
        )

    async def post(self, url: str, **kwargs) -> ResponseData:
        response = await self.request(url, "POST", **kwargs)

        return ResponseData(
            url=url,
            html=response.text if response else ""
        )