# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Segment source Queries for Dex Flows."""

from .client import (
    Client,
    Config,
    CreateSourceOperation,
    Credentials,
    DeleteSourceOperation,
    GetSourceOperation,
    ListSourcesOperation,
    UpdateSourceOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    CreateSourceInput,
    DeletedSource,
    DeleteSourceInput,
    GetSourceInput,
    ListSourcesInput,
    SourcePage,
    SourceProfile,
    UpdateSourceInput,
)
from .steps import (
    new_create_source_step,
    new_delete_source_step,
    new_get_source_step,
    new_list_sources_step,
    new_update_source_step,
)

__all__ = [
    "CreateSourceOperation",
    "DeleteSourceOperation",
    "ListSourcesOperation",
    "UpdateSourceOperation",
    "CreateSourceInput",
    "DeleteSourceInput",
    "ListSourcesInput",
    "UpdateSourceInput",
    "DeletedSource",
    "SourcePage",
    "new_create_source_step",
    "new_delete_source_step",
    "new_list_sources_step",
    "new_update_source_step",
    "SourceProfile",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "GetSourceInput",
    "GetSourceOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_get_source_step",
    "new_project_connection",
]
