# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify exact sitemap counts and secret handling through the public Query."""

import json
from uuid import uuid4

import httpx
import pytest
from dex.codec import CodecRegistry
from dex_connectors.sdk import Call, CallID, ConnectionRef, SecretString, StaticCredentialProvider, run_query

from dex_connectors.google_search_console import Client, Config, Credentials, GetSitemapInput, Sitemap


@pytest.mark.parametrize(
    ("fragment", "branch", "expected_counts"),
    [
        (
            '"errors":"9223372036854775807","warnings":"0"',
            "found",
            {"errors": 9223372036854775807, "warnings": 0},
        ),
        ('"errors":"9223372036854775808"', "invalidResponse", {}),
        ('"type":"site\\u002dsecret"', "defect", {}),
    ],
)
async def test_sitemap_numeric_and_secret_fields(
    fragment: str, branch: str, expected_counts: dict[str, int]
) -> None:
    reference = ConnectionRef("google-search-console", "google-search-console")
    keys = Credentials(
        "test-client",
        SecretString("site-secret"),
        SecretString("example-token"),
        SecretString("example-refresh-token"),
    )
    feed = "https://example.com/feed.xml"
    body = '{"path":"' + feed + '",' + fragment + "}"
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, content=body))
    ) as http:
        operation = Client(Config(), StaticCredentialProvider({reference: keys}), http).get_sitemap()
        call = Call(CallID(str(uuid4())), reference, operation.definition().operation)
        result = await run_query(operation, call, GetSitemapInput("sc-domain:example.com", feed))
        assert result.branch == branch
        encoded = CodecRegistry().resolve(Sitemap).encode(result.value).data
        assert isinstance(encoded, (str, bytes))
        assert json.loads(encoded) == (
            {"path": feed, **expected_counts} if branch == "found" else {"path": ""}
        )
