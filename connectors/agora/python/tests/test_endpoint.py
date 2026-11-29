# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Validate the configured provider endpoint before constructing a transport."""

import pytest
from dex_connectors.sdk import StaticCredentialProvider

from dex_connectors.agora import Client, Config


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://api.agora.io/x",
        "https://api.agora.io/x/../",
        "https://user@api.agora.io",
        "https://api.agora.io?secret=test",
    ],
)
def test_invalid_endpoint(endpoint: str) -> None:
    with pytest.raises(ValueError):
        Client(Config(base_url=endpoint), StaticCredentialProvider({}))
