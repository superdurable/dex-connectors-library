# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Microsoft To Do queries for Dex Flows."""

from .client import (
    Client,
    Config,
    Credentials,
    GetLinkedResourceOperation,
    GetTaskListOperation,
    GetTaskOperation,
    ListLinkedResourcesOperation,
    ListTaskListsOperation,
    ListTasksOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    GetLinkedResourceInput,
    GetTaskInput,
    GetTaskListInput,
    LinkedResource,
    LinkedResourcesPage,
    ListLinkedResourcesInput,
    ListTaskListsInput,
    ListTasksInput,
    Task,
    TaskList,
    TaskListsPage,
    TasksPage,
)
from .steps import (
    new_get_linked_resource_step,
    new_get_task_list_step,
    new_get_task_step,
    new_list_linked_resources_step,
    new_list_task_lists_step,
    new_list_tasks_step,
)

__all__ = [
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "ListTaskListsInput",
    "ListTaskListsOperation",
    "ListTasksInput",
    "ListTasksOperation",
    "Task",
    "TaskList",
    "TaskListsPage",
    "TasksPage",
    "new_connection",
    "new_connection_with_operations",
    "new_list_task_lists_step",
    "new_list_tasks_step",
    "new_project_connection",
    "GetLinkedResourceInput",
    "GetTaskInput",
    "GetTaskListInput",
    "LinkedResource",
    "LinkedResourcesPage",
    "ListLinkedResourcesInput",
    "GetLinkedResourceOperation",
    "GetTaskListOperation",
    "GetTaskOperation",
    "ListLinkedResourcesOperation",
    "new_get_linked_resource_step",
    "new_get_task_step",
    "new_get_task_list_step",
    "new_list_linked_resources_step",
]
