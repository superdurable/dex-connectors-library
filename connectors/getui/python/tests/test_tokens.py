# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Exercise concurrent token reuse and credential rotation on one Worker client."""

import asyncio
from datetime import UTC, datetime

import httpx
import pytest
from dex_connectors.sdk import ConnectionRef, SecretString, StaticCredentialProvider

from dex_connectors.getui import Client, Config, Credentials


class _TokenExchange:
    def __init__(self) -> None:
        self.entered = asyncio.Event()
        self.release = asyncio.Event()
        self.attempts = 0

    async def authenticate(self, request: httpx.Request) -> httpx.Response:
        self.attempts += 1
        token = f"token-{self.attempts}"
        self.entered.set()
        await self.release.wait()
        return httpx.Response(200, json={"code": 0, "data": {"token": token, "expire_time": "4102444800000"}})


@pytest.mark.asyncio
async def test_token_scope_and_concurrent_acquisition() -> None:
    """Concurrent callers share an exchange, while a rotated MasterSecret requires a new one."""
    exchange = _TokenExchange()
    first = Credentials("test-app", SecretString("test-key"), SecretString("first"))
    second = Credentials("test-app", SecretString("test-key"), SecretString("second"))
    provider = StaticCredentialProvider({ConnectionRef("getui", "getui"): first})
    async with httpx.AsyncClient(transport=httpx.MockTransport(exchange.authenticate)) as http:
        client = Client(Config(), provider, http, lambda: datetime(2026, 1, 1, tzinfo=UTC))
        leader = asyncio.create_task(client.token_for(first))
        await asyncio.wait_for(exchange.entered.wait(), 5)
        follower = asyncio.create_task(client.token_for(first))
        exchange.release.set()
        assert await asyncio.gather(leader, follower) == [("token-1", None), ("token-1", None)]
        assert await client.token_for(second) == ("token-2", None)
        assert await client.token_for(first) == ("token-1", None)
        assert exchange.attempts == 2
