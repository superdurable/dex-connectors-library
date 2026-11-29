# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""JSON decoding rules shared by Harvest provider responses."""


def reject_nonfinite_json_number(value: str) -> None:
    raise ValueError("invalid JSON number")
