# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# CreateTaskInput supplies a parent folder and task title.
@dataclass(frozen=True, slots=True)
class CreateTaskInput:
    # FolderID is the destination folder's non-secret Wrike ID.
    folder_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'folderId'})
    # Title is the nonempty task title.
    title: str = ''
    # Description is optional task text.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CreateTaskInput, '__module__', 'dex_connectors.wrike.models')


# TaskStatus excludes descriptions, custom fields, and assignees.
@dataclass(frozen=True, slots=True)
class TaskStatus:
    # ID is the Wrike task ID.
    id: str = ''
    # Title is the task's display title.
    title: str = ''
    # Status is the task state such as Active.
    status: str = ''


setattr(TaskStatus, '__module__', 'dex_connectors.wrike.models')


# DeleteTaskInput identifies the task to move to the Recycle Bin.
@dataclass(frozen=True, slots=True)
class DeleteTaskInput:
    # TaskID is the target task's non-secret Wrike ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})


setattr(DeleteTaskInput, '__module__', 'dex_connectors.wrike.models')


# GetTaskInput selects a task by its non-secret Wrike ID.
@dataclass(frozen=True, slots=True)
class GetTaskInput:
    # TaskID is the ID shown in Wrike Tasks or returned by the API.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})


setattr(GetTaskInput, '__module__', 'dex_connectors.wrike.models')


# ListTasksInput selects tasks in one folder.
@dataclass(frozen=True, slots=True)
class ListTasksInput:
    # FolderID is the non-secret folder ID from Wrike.
    folder_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'folderId'})
    # Title filters tasks by a contained title fragment.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PageSize is the requested page size; zero uses Wrike's default.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # NextPageToken continues a previous page; blank starts at the first page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})


setattr(ListTasksInput, '__module__', 'dex_connectors.wrike.models')


# TaskPage contains one page of task summaries.
@dataclass(frozen=True, slots=True)
class TaskPage:
    # Data contains the tasks returned by Wrike.
    data: tuple[TaskStatus, ...] = ()
    # NextPageToken continues pagination when nonempty.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


TaskPage.__annotations__['data'] = tuple[TaskStatus, ...] | None
TaskPage.__dataclass_fields__['data'].type = tuple[TaskStatus, ...] | None
setattr(TaskPage, '__module__', 'dex_connectors.wrike.models')


# UpdateTaskInput replaces a task title or status.
@dataclass(frozen=True, slots=True)
class UpdateTaskInput:
    # TaskID is the target task's non-secret Wrike ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # Title replaces the current title when nonempty.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Status replaces the current status when nonempty.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(UpdateTaskInput, '__module__', 'dex_connectors.wrike.models')
