# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Fetch size-bounded public documents, validating each redirect independently."""

import asyncio
import gzip
import io
import ipaddress
import re
import socket
import ssl
import zlib
from dataclasses import dataclass
from datetime import datetime
from email.message import Message
from urllib.parse import urljoin, urlsplit, urlunsplit

import httpx
from dex_connectors.sdk import FailureKind
from dex_connectors.sdk.providerhttp import AddressRefusal, parse_retry_after

from ._generated.config import Config

_FEED = (
    "application/feed+json, application/atom+xml, application/rss+xml, "
    "application/rdf+xml;q=0.9, application/xml;q=0.8, text/xml;q=0.8, "
    "application/json;q=0.7, */*;q=0.5"
)
_HEAD = "text/html, application/xhtml+xml;q=0.9, */*;q=0.1"
_SITEMAP = "application/xml, text/xml;q=0.9, application/gzip;q=0.8, */*;q=0.5"
_PAGE = "text/html, application/xhtml+xml;q=0.9, text/plain;q=0.8, */*;q=0.1"
_ACCEPT = {
    "readFeed": _FEED,
    "readPageMetadata": _HEAD,
    "discoverFeeds": _HEAD,
    "readSitemap": _SITEMAP,
    "readPage": _PAGE,
}
_EXPECTED = {
    _FEED: "a feed",
    _SITEMAP: "a sitemap",
    _HEAD: "an HTML page",
    _PAGE: "an HTML or plain-text page",
}
_PRIVATE = tuple(
    ipaddress.ip_network(prefix)
    for prefix in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "fc00::/7", "100.64.0.0/10")
)
_REFUSAL = "the URL resolves to an address the connector will not connect to: "


class FetchFailure(Exception):
    def __init__(self, branch: str, kind: FailureKind, message: str, delay: float = 0) -> None:
        super().__init__(message)
        self.branch = branch
        self.kind = kind
        self.delay = delay


def invalid_response(message: str) -> FetchFailure:
    return FetchFailure("invalidResponse", FailureKind.PROTOCOL, message)


def request_url(raw: str) -> str:
    if not isinstance(raw, str):
        raise ValueError("url must be a string")
    url = raw.strip()
    if not url or len(url.encode()) > 2048 or re.search(r"[\s\x00-\x1f\x7f\\]", url):
        raise ValueError("url must be an absolute http or https URL of at most 2048 bytes without spaces")
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError as error:
        raise ValueError("url must contain a valid host and port") from error
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username is not None:
        raise ValueError("url must be an absolute http or https URL without user information")
    host = parts.netloc
    if parts.scheme == "http" and port is not None:
        if port != 80:
            raise ValueError("an http url can name only port 80")
        host = host.rsplit(":", 1)[0]
    return urlunsplit(("https", host, parts.path, parts.query, ""))


def _check_literal(url: str) -> None:
    host = urlsplit(url).hostname or ""
    try:
        address = ipaddress.ip_address(host.split("%")[0])
    except ValueError:
        return
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped:
        address = address.ipv4_mapped
    if address.is_link_local or str(address) == "fd00:ec2::254":
        reason = "link-local addresses, which include the cloud metadata address, are never allowed"
    elif address.is_unspecified or address.is_multicast or str(address) == "255.255.255.255":
        reason = "only unicast addresses are allowed"
    elif address.is_loopback or any(address in network for network in _PRIVATE):
        reason = "only public addresses are allowed"
    else:
        return
    raise FetchFailure("unreachable", FailureKind.VALIDATION, _REFUSAL + reason)


def _accepts(accept: str, media: str) -> bool:
    if accept in (_PAGE, _HEAD):
        return media in ("", "text/html", "application/xhtml+xml") or (
            accept == _PAGE and media == "text/plain"
        )
    if media in ("", "application/gzip", "application/x-gzip", "application/xml", "application/octet-stream"):
        return True
    if media.startswith("text/"):
        return media not in ("text/css", "text/javascript")
    return media.startswith("application/") and (
        media.endswith("+xml")
        or (accept == _FEED and (media.endswith("+json") or media == "application/json"))
    )


def safe_header(value: str, limit: int) -> bool:
    return len(value) <= limit and all(32 <= ord(character) <= 126 for character in value)


@dataclass(frozen=True)
class Document:
    url: str
    status: int
    etag: str
    last_modified: str
    body: bytes = b""
    media: str = ""
    charset: str = ""
    truncated: bool = False


async def _body(response: httpx.Response, maximum: int, prefix: bool, accept: str) -> tuple[bytes, bool]:
    if response.is_stream_consumed:
        body = response.content[: maximum + 1]
    else:
        buffer = bytearray()
        # Request identity encoding. Bound decompression even if the server sends gzip anyway.
        encoding = response.headers.get("Content-Encoding", "identity").strip().lower()
        if encoding not in ("", "identity", "gzip", "deflate"):
            raise invalid_response("the response content encoding is unsupported")
        decoder = (
            zlib.decompressobj(31 if encoding == "gzip" else 15) if encoding in ("gzip", "deflate") else None
        )
        received = 0
        async for chunk in response.aiter_raw(chunk_size=65536):
            received += len(chunk)
            if decoder is not None and received > maximum + 65536:
                raise FetchFailure(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "the compressed response exceeds the connection limit",
                )
            remaining = maximum + 1 - len(buffer)
            buffer.extend(decoder.decompress(chunk, remaining) if decoder else chunk[:remaining])
            if len(buffer) > maximum:
                break
        if decoder and len(buffer) <= maximum and not decoder.eof:
            raise invalid_response("the compressed response was incomplete")
        body = bytes(buffer)
    if len(body) <= maximum and accept in (_FEED, _SITEMAP) and body.startswith(b"\x1f\x8b"):
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(body)) as compressed:
                body = compressed.read(maximum + 1)
        except (EOFError, OSError, zlib.error) as error:
            raise invalid_response("the gzip-compressed body is malformed") from error
    if len(body) > maximum and not prefix:
        raise FetchFailure(
            "invalidResponse",
            FailureKind.RESPONSE_TOO_LARGE,
            "the response is larger than the connection's limit for " + _EXPECTED[accept],
        )
    return body[:maximum], len(body) > maximum


def transport_failure(error: BaseException) -> FetchFailure:
    cause: BaseException | None = error
    while cause:
        if isinstance(cause, AddressRefusal):
            return FetchFailure("unreachable", FailureKind.VALIDATION, _REFUSAL + cause.reason)
        if isinstance(cause, ssl.SSLCertVerificationError):
            return FetchFailure(
                "unreachable", FailureKind.TRANSPORT, "the site's TLS certificate failed verification"
            )
        if isinstance(cause, ssl.SSLError) and cause.reason in {"WRONG_VERSION_NUMBER", "UNKNOWN_PROTOCOL"}:
            return FetchFailure(
                "unreachable", FailureKind.TRANSPORT, "the site does not serve https on the requested port"
            )
        if isinstance(cause, socket.gaierror) and cause.errno == socket.EAI_NONAME:
            return FetchFailure("unreachable", FailureKind.TRANSPORT, "the host does not exist")
        cause = cause.__cause__ or cause.__context__
    return FetchFailure(
        "retry", FailureKind.TRANSPORT, "the request failed before a complete response arrived"
    )


async def fetch(
    client: httpx.AsyncClient,
    config: Config,
    operation: str,
    url: str,
    etag: str,
    modified: str,
    now: datetime,
) -> Document:
    accept = _ACCEPT[operation]
    prefix = accept == _HEAD
    headers = {"Accept": accept, "User-Agent": config.user_agent}
    if etag:
        headers["If-None-Match"] = etag
    if modified:
        headers["If-Modified-Since"] = modified
    for hop in range(6):
        async with asyncio.timeout(config.timeout_seconds):
            _check_literal(url)
            response = await client.send(
                httpx.Request("GET", url, headers=headers), stream=True, follow_redirects=False, auth=None
            )
            try:
                status = response.status_code
                if status in (301, 302, 303, 307, 308):
                    if hop == 5:
                        raise invalid_response("the URL redirected more than 5 times")
                    location = response.headers.get("Location", "").strip()
                    if not location:
                        raise invalid_response("a redirect named no usable http or https URL")
                    try:
                        url = request_url(urljoin(url, location))
                    except ValueError as error:
                        raise invalid_response("a redirect named no usable http or https URL") from error
                    continue
                new_etag, new_modified = (
                    value if safe_header(value, 1024) else ""
                    for value in (response.headers.get("ETag", ""), response.headers.get("Last-Modified", ""))
                )
                if status == 304:
                    if not etag and not modified:
                        raise invalid_response(
                            "the site answered 304 Not Modified to a request without validators"
                        )
                    return Document(url, status, new_etag or etag, new_modified or modified)
                message = f"the site answered HTTP {status}"
                if status in (404, 410):
                    raise FetchFailure("notFound", FailureKind.NOT_FOUND, message)
                if status in (408, 425, 429) or 500 <= status <= 599:
                    kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                    raise FetchFailure(
                        "retry",
                        kind,
                        message,
                        parse_retry_after(response.headers.get("Retry-After", ""), now),
                    )
                if status >= 400:
                    raise FetchFailure(
                        "providerRejected",
                        FailureKind.PROVIDER_REJECTION,
                        f"the site refused the request with HTTP {status}",
                    )
                if status == 204 or not 200 <= status < 300:
                    raise invalid_response(message + " instead of " + _EXPECTED[accept])
                content_type = response.headers.get("Content-Type", "")
                media = content_type.split(";", 1)[0].lower().strip()
                if not _accepts(accept, media):
                    raise invalid_response(
                        "the URL serves an unsupported media type for " + _EXPECTED[accept]
                    )
                mime = Message()
                mime["Content-Type"] = content_type
                try:
                    body, truncated = await _body(
                        response,
                        config.max_page_bytes if prefix else config.max_document_bytes,
                        prefix,
                        accept,
                    )
                except zlib.error as error:
                    raise invalid_response("the gzip-compressed body is malformed") from error
                return Document(
                    url,
                    status,
                    new_etag,
                    new_modified,
                    body,
                    media,
                    mime.get_content_charset() or "",
                    truncated,
                )
            finally:
                await response.aclose()
    raise AssertionError("redirect loop exhausted without returning")
