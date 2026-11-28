# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Meta Graph API error envelope decisions used by Query retry decisions."""

import json
from dataclasses import dataclass
from typing import Any

_THROTTLE_CODES = frozenset({4, 17, 32, 341, 613})


@dataclass(frozen=True, slots=True)
class GraphError:
    """The Graph API error fields used for retry decisions."""

    code: int
    is_transient: bool

    @property
    def is_throttled(self) -> bool:
        """Report Meta's documented rate-limit codes, which Graph returns with HTTP 4xx."""
        return self.code in _THROTTLE_CODES or 80000 <= self.code <= 80014


def _reject_nonfinite(token: str) -> None:
    raise ValueError("invalid JSON number")


def decode_graph_json(body: bytes) -> Any:
    """Decode a bounded UTF-8 Graph response, including Go-compatible replacement of invalid bytes."""
    return json.loads(body.decode("utf-8", errors="replace"), parse_constant=_reject_nonfinite)


def graph_fields(value: object) -> dict[str, Any] | None:
    """Match the case-insensitive field names accepted by the Graph wire structs."""
    if not isinstance(value, dict):
        return None
    return {key.lower(): field for key, field in value.items()}


def decode_graph_error(body: bytes) -> GraphError | None:
    """Return None when the body is not a Graph API error envelope."""
    try:
        document = graph_fields(decode_graph_json(body))
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(document, dict):
        return None
    error = graph_fields(document.get("error"))
    if not isinstance(error, dict):
        return None
    code = error.get("code")
    is_transient = error.get("is_transient")
    code = 0 if code is None else code
    is_transient = False if is_transient is None else is_transient
    if type(code) is not int or not -(1 << 63) <= code < (1 << 63) or type(is_transient) is not bool:
        return None
    return GraphError(code, is_transient)
