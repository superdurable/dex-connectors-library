# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Validate the configured provider endpoint before constructing a transport."""

import pytest
from dex_connectors.sdk import StaticCredentialProvider

from dex_connectors.emq import Client, Config


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://host/public_api/v1/",
        "https://host/other",
        "https://host/x/../public_api/v1",
        "http://127.0.0.2/public_api/v1",
        "https://user@host/public_api/v1",
        "https://host/%70ublic_api/v1",
    ],
)
def test_invalid_endpoint(endpoint: str) -> None:
    with pytest.raises(ValueError):
        Client(Config(platform_endpoint=endpoint), StaticCredentialProvider({}))
