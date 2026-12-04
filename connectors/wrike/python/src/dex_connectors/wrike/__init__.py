# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Wrike task Queries for Dex Flows."""

from .client import (
    Client,
    Config,
    CreateTaskOperation,
    Credentials,
    DeleteTaskOperation,
    GetTaskOperation,
    ListTasksOperation,
    UpdateTaskOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    CreateTaskInput,
    DeleteTaskInput,
    GetTaskInput,
    ListTasksInput,
    TaskPage,
    TaskStatus,
    UpdateTaskInput,
)
from .steps import (
    new_create_task_step,
    new_delete_task_step,
    new_get_task_step,
    new_list_tasks_step,
    new_update_task_step,
)

__all__ = [
    "CreateTaskOperation",
    "DeleteTaskOperation",
    "ListTasksOperation",
    "UpdateTaskOperation",
    "CreateTaskInput",
    "DeleteTaskInput",
    "ListTasksInput",
    "UpdateTaskInput",
    "TaskPage",
    "new_create_task_step",
    "new_delete_task_step",
    "new_list_tasks_step",
    "new_update_task_step",
    "TaskStatus",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "GetTaskInput",
    "GetTaskOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_get_task_step",
    "new_project_connection",
]
