# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Constant Contact transport outcomes and shared contact decoding."""

import json
import re
from dataclasses import dataclass
from typing import Any

from .models import ContactMetadata

_CONTACT_ID = re.compile(r"[a-fA-F0-9]{8}-(?:[a-fA-F0-9]{4}-){3}[a-fA-F0-9]{12}\Z")


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded response or classified request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _invalid_constant(_token: str) -> Any:
    raise ValueError("non-JSON numeric constant")


def _parse_json(raw: bytes | str) -> object:
    return json.loads(raw, parse_constant=_invalid_constant)


def _decode_contact(raw: Any) -> ContactMetadata:
    if not isinstance(raw, dict):
        raise ValueError("contact is not an object")
    contact_id = raw.get("contact_id")
    if not isinstance(contact_id, str) or _CONTACT_ID.fullmatch(contact_id) is None:
        raise ValueError("contact identity missing")
    email = raw.get("email_address")
    if email is None:
        email = {}
    if not isinstance(email, dict):
        raise ValueError("invalid email channel")
    values = tuple(
        value if value is not None else ""
        for value in (
            email.get("address"),
            raw.get("first_name"),
            raw.get("last_name"),
            email.get("permission_to_send"),
        )
    )
    if not all(isinstance(value, str) for value in values):
        raise ValueError("invalid contact field")
    return ContactMetadata(contact_id, *values)
