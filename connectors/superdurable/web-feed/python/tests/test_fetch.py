# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded responses, validator handling and public HTTPS policy."""

import gzip
from collections.abc import AsyncIterator

import httpx
import pytest
from dex_connectors.sdk import FailureKind

from dex_connectors.superdurable_web_feed import Client, Config, ReadFeedInput
from dex_connectors.superdurable_web_feed._document import parse_xml
from dex_connectors.superdurable_web_feed._fetch import _FEED, _HEAD, FetchFailure, _body


class _Stream(httpx.AsyncByteStream):
    def __init__(self, data: bytes) -> None:
        self.data = data

    async def __aiter__(self) -> AsyncIterator[bytes]:
        yield self.data


@pytest.mark.parametrize("encoding", ["gzip", "identity"])
async def test_compressed_feed_cannot_exceed_document_limit(encoding: str) -> None:
    response = httpx.Response(
        200, headers={"Content-Encoding": encoding}, stream=_Stream(gzip.compress(b" " * 100000))
    )
    try:
        with pytest.raises(FetchFailure) as caught:
            await _body(response, 1024, False, _FEED)
        assert caught.value.kind == FailureKind.RESPONSE_TOO_LARGE
    finally:
        await response.aclose()


async def test_compressed_html_prefix_stops_at_limit() -> None:
    response = httpx.Response(
        200, headers={"Content-Encoding": "gzip"}, stream=_Stream(gzip.compress(b"x" * 65536))
    )
    try:
        assert await _body(response, 1024, True, _HEAD) == (b"x" * 1024, True)
    finally:
        await response.aclose()


async def test_mock_transport_separates_request_headers_from_caller() -> None:
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(
                302, headers={"Location": "https://second.example/feed", "Set-Cookie": "site=one"}
            )
        return httpx.Response(304)

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(answer),
        headers={"Authorization": "unused"},
        cookies={"ambient": "unused"},
    ) as caller:
        client = Client(Config(), caller)
        try:
            result = await client.read_feed().invoke(
                None, ReadFeedInput(url="http://first.example:80/feed", etag='"previous"')
            )
        finally:
            await client.aclose()
    assert result.branch == "notModified"
    assert len(requests) == 2
    for request in requests:
        assert request.url.scheme == "https"
        assert "Authorization" not in request.headers and "Cookie" not in request.headers
        assert request.headers["If-None-Match"] == '"previous"'


def test_xml_declaration_precedes_header_charset() -> None:
    xml = '<?xml version="1.0" encoding="ISO-8859-1"?><title>Café</title>'.encode("latin1")
    assert parse_xml(xml, "utf-8").text == "Café"


def test_xml_nesting_limit() -> None:
    with pytest.raises(ValueError, match="nested too deeply"):
        parse_xml(b"<a>" * 129 + b"</a>" * 129, "")
