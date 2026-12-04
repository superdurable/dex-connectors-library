# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Facebook Pages Queries and text publishing for Dex Flows."""

from .client import (
    Client,
    Config,
    Credentials,
    DeletePostOperation,
    GetPostOperation,
    ListPostsOperation,
    UpdatePostOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    ChangedPost,
    DeletePostInput,
    GetPostInput,
    ListPostsInput,
    PagePostMetadata,
    PagePostsPage,
    PublishedPost,
    PublishTextPostInput,
    UpdatePostInput,
)
from .publish import PublishTextPostOperation
from .steps import (
    new_delete_post_step,
    new_get_post_step,
    new_list_posts_step,
    new_publish_text_post_step,
    new_update_post_step,
)

__all__ = [
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "ChangedPost",
    "DeletePostInput",
    "DeletePostOperation",
    "UpdatePostInput",
    "UpdatePostOperation",
    "new_delete_post_step",
    "new_update_post_step",
    "GetPostInput",
    "GetPostOperation",
    "PagePostMetadata",
    "PagePostsPage",
    "PublishTextPostInput",
    "PublishTextPostOperation",
    "PublishedPost",
    "ListPostsInput",
    "ListPostsOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_get_post_step",
    "new_list_posts_step",
    "new_publish_text_post_step",
    "new_project_connection",
]
