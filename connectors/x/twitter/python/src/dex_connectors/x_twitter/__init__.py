# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""X post Queries for Dex Flows."""

from .client import (
    Client,
    Config,
    Credentials,
    GetPostOperation,
    GetUserOperation,
    SearchRecentPostsOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import GetPostInput, GetUserInput, PostMetadata, PostPage, SearchRecentPostsInput, UserMetadata
from .steps import new_get_post_step, new_get_user_step, new_search_recent_posts_step

__all__ = [
    "GetUserInput",
    "GetUserOperation",
    "PostPage",
    "SearchRecentPostsInput",
    "SearchRecentPostsOperation",
    "UserMetadata",
    "new_get_user_step",
    "new_search_recent_posts_step",
    "PostMetadata",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "GetPostInput",
    "GetPostOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_get_post_step",
    "new_project_connection",
]
