# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Azure DevOps Queries for Dex Flows."""

from .client import (
    Client,
    Config,
    Credentials,
    GetWorkItemOperation,
    ListProjectsOperation,
    QueryWorkItemsOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    GetWorkItemInput,
    ListProjectsInput,
    ProjectMetadata,
    Projects,
    QueryWorkItemsInput,
    WorkItemIDs,
    WorkItemMetadata,
)
from .steps import new_get_work_item_step, new_list_projects_step, new_query_work_items_step

__all__ = [
    "new_query_work_items_step",
    "QueryWorkItemsInput",
    "WorkItemIDs",
    "QueryWorkItemsOperation",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "WorkItemMetadata",
    "ProjectMetadata",
    "Projects",
    "GetWorkItemInput",
    "GetWorkItemOperation",
    "ListProjectsInput",
    "ListProjectsOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_get_work_item_step",
    "new_list_projects_step",
    "new_project_connection",
]
