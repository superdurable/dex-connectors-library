# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Meta Graph API error envelope decisions used by Query retry decisions."""

import json
from dataclasses import dataclass
from typing import Any, NoReturn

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


def decode_graph_document(body: bytes) -> Any:
    """Decode a Graph document with the field-name matching used by the Go connector."""
    return json.loads(
        body.decode("utf-8", errors="replace"),
        object_pairs_hook=lambda pairs: {key.lower().replace("ſ", "s"): value for key, value in pairs},
        parse_constant=_reject_non_json_number,
    )


def _reject_non_json_number(token: str) -> NoReturn:
    raise ValueError("invalid JSON number")


def decode_graph_error(body: bytes) -> GraphError | None:
    """Return None when the body is not a Graph API error envelope."""
    try:
        document = decode_graph_document(body)
    except (ValueError, RecursionError):
        return None
    if not isinstance(document, dict):
        return None
    error = document.get("error")
    if not isinstance(error, dict):
        return None
    code = error.get("code")
    is_transient = error.get("is_transient")
    code = 0 if code is None else code
    is_transient = False if is_transient is None else is_transient
    if type(code) is not int or not -(1 << 63) <= code < (1 << 63) or type(is_transient) is not bool:
        return None
    return GraphError(code, is_transient)
