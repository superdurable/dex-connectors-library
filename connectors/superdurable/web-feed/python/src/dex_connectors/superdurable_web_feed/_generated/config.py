# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Config:

    timeout_seconds: float = 15
    max_document_bytes: int = 10485760
    max_page_bytes: int = 1048576
    user_agent: str = "Mozilla/5.0 (compatible; DexWebFeed; +https://connectors.superdurable.io)"

setattr(Config, '__module__', 'dex_connectors.superdurable_web_feed.client')
