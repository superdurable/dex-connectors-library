# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Shared validation and Elasticsearch response classification."""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Any

from dex_connectors.sdk import FailureKind

if TYPE_CHECKING:
    from .client import Exchange

_INDEX = re.compile(r"^[a-z0-9.][a-z0-9._-]*$")


def _valid_index(index: str) -> bool:
    return bool(index and len(index) <= 255 and _INDEX.fullmatch(index) and index not in (".", ".."))


def _valid_document_id(document_id: str) -> bool:
    try:
        size = len(document_id.encode("utf-8"))
    except UnicodeEncodeError:
        return False
    return 0 < size <= 512 and not any(character in document_id for character in "\r\n\x00")


def _parse_json(body: bytes) -> Any:
    try:
        return json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return None


def _rejection_kind(status: int) -> FailureKind:
    if status == 401:
        return FailureKind.AUTHENTICATION
    if status == 403:
        return FailureKind.AUTHORIZATION
    return FailureKind.PROVIDER_REJECTION


def _is_definite_refusal(exchange: Exchange) -> bool:
    if exchange.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    body = _parse_json(exchange.body)
    if not isinstance(body, dict) or any(key in body for key in ("_id", "_index", "result", "acknowledged")):
        return False
    error = body.get("error")
    return isinstance(error, dict) and isinstance(error.get("type"), str) and bool(error["type"])
