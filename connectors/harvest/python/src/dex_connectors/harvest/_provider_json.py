# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""JSON decoding rules shared by Harvest provider responses."""

import json
from typing import Any

import httpx
from dex_connectors.sdk.providerhttp import BodyTooLargeError, ProviderTransportError, read_bounded_body


def reject_nonfinite_json_number(value: str) -> None:
    raise ValueError("invalid JSON number")


async def is_definite_refusal(response: httpx.Response, limit: int) -> bool:
    try:
        body = await read_bounded_body(response, min(limit, 65536))
        data = json.loads(body.decode("utf-8", errors="replace"), parse_constant=reject_nonfinite_json_number)
    except (BodyTooLargeError, ProviderTransportError, ValueError, RecursionError):
        return False
    if not isinstance(data, dict) or set(data) != {"error"}:
        return False
    error = data["error"]
    if isinstance(error, str):
        return any(not char.isspace() or "\x1c" <= char <= "\x1f" for char in error)
    if not isinstance(error, dict):
        return False
    fields = {key.lower(): value for key, value in error.items()}
    return (
        type(fields.get("code")) is int
        and fields["code"] == response.status_code
        and isinstance(fields.get("status"), str)
        and bool(fields["status"])
    )


def provider_fields(fields: dict[str, Any]) -> dict[str, Any]:
    return {key.lower().replace("ſ", "s").replace("K", "k"): value for key, value in fields.items()}
