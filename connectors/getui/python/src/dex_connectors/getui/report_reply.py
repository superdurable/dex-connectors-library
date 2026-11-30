# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Decode Getui's typed token and report envelopes in provider field order."""

import json
from typing import Any

from .models import GetDailyPushReportOutput


class _Fields(list[tuple[str, Any]]):
    pass


_FOLD = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZſK", "abcdefghijklmnopqrstuvwxyzsk")
_TOTAL_FIELDS = ("request_num", "msg_num", "target_num", "receive_num", "display_num", "click_num")


def _members(value: Any) -> _Fields:
    if value is None:
        return _Fields()
    if not isinstance(value, _Fields):
        raise ValueError("expected an object")
    return value


def _invalid_number(value: str) -> None:
    raise ValueError("invalid JSON number")


def _envelope(body: bytes) -> _Fields:
    return _members(
        json.loads(
            body.decode("utf-8", errors="replace"), object_pairs_hook=_Fields, parse_constant=_invalid_number
        )
    )


def _integer(value: Any) -> int | None:
    if value is None:
        return None
    if type(value) is not int or not -(1 << 63) <= value < 1 << 63:
        raise ValueError("invalid Getui integer")
    return value


def token_reply(body: bytes) -> tuple[int, str, str]:
    """Read the auth status, token, and decimal expiry in epoch milliseconds."""
    code = None
    token = expiry = ""
    for key, value in _envelope(body):
        key = key.translate(_FOLD)
        if key == "code":
            code = _integer(value)
        elif key == "data":
            for name, member in _members(value):
                name = name.translate(_FOLD)
                if member is None or name not in ("token", "expire_time"):
                    continue
                if not isinstance(member, str):
                    raise ValueError("invalid token response")
                if name == "token":
                    token = member
                else:
                    expiry = member
    if code is None:
        raise ValueError("missing status")
    return code, token, expiry


def report_reply(body: bytes, date: str) -> tuple[int, GetDailyPushReportOutput | None]:
    """Validate each typed count and return totals for the selected day."""
    code = None
    days: dict[str, dict[str, int | None]] = {}
    for key, value in _envelope(body):
        key = key.translate(_FOLD)
        if key == "code":
            code = _integer(value)
        elif key == "data":
            if value is None:
                days.clear()
            for day, entry in _members(value):
                totals: dict[str, int | None] = {}
                for name, item in _members(entry):
                    if name.translate(_FOLD) == "total":
                        for field, count in _members(item):
                            field = field.translate(_FOLD)
                            if field in _TOTAL_FIELDS:
                                totals[field] = _integer(count)
                days[day] = totals
    if code is None:
        raise ValueError("missing status")
    if set(days) != {date}:
        return code, None
    counts: list[int] = []
    for field in _TOTAL_FIELDS:
        amount = days[date].get(field)
        if amount is None or amount < (-1 if field == "display_num" else 0):
            return code, None
        counts.append(amount)
    return code, GetDailyPushReportOutput(date, *counts)
