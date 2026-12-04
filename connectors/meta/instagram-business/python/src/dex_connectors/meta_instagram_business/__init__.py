# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Instagram Business media Queries for Dex Flows."""

from .client import Client, Config, Credentials, GetAccountOperation, GetMediaOperation, ListMediaOperation
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    GetAccountInput,
    GetMediaInput,
    InstagramAccount,
    InstagramMedia,
    ListMediaInput,
    MediaListPage,
)
from .steps import new_get_account_step, new_get_media_step, new_list_media_step

__all__ = [
    "GetAccountInput",
    "InstagramAccount",
    "GetMediaInput",
    "GetAccountOperation",
    "GetMediaOperation",
    "new_get_account_step",
    "new_get_media_step",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "InstagramMedia",
    "ListMediaInput",
    "ListMediaOperation",
    "MediaListPage",
    "new_connection",
    "new_connection_with_operations",
    "new_list_media_step",
    "new_project_connection",
]
