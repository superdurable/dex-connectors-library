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


# GetTaskInput selects a task by its non-secret Teamwork ID.
@dataclass(frozen=True, slots=True)
class GetTaskInput:
    # TaskID is the ID shown in Teamwork Tasks or returned by the API.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})


setattr(GetTaskInput, '__module__', 'dex_connectors.teamwork.models')


# TaskSummary excludes descriptions and assignee details.
@dataclass(frozen=True, slots=True)
class TaskSummary:
    # ID is the Teamwork task ID.
    id: str = ''
    # Name is the task title.
    name: str = ''
    # Status is the task workflow state such as pending.
    status: str = ''


setattr(TaskSummary, '__module__', 'dex_connectors.teamwork.models')


# ListTasksInput selects one bounded Teamwork task page.
@dataclass(frozen=True, slots=True)
class ListTasksInput:
    # Page is one-based; zero selects the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageSize is from 1 through 500; zero selects 50.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListTasksInput, '__module__', 'dex_connectors.teamwork.models')


# TaskPage contains task identity and state without private task details.
@dataclass(frozen=True, slots=True)
class TaskPage:
    # Tasks are the task summaries in this page.
    tasks: tuple[TaskSummary, ...] = ()
    # Page is the requested one-based page.
    page: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tasks', _replace_nil_slices(self.tasks, 1))


TaskPage.__annotations__['tasks'] = tuple[TaskSummary, ...] | None
TaskPage.__dataclass_fields__['tasks'].type = tuple[TaskSummary, ...] | None
setattr(TaskPage, '__module__', 'dex_connectors.teamwork.models')


# CreateTaskInput names a new task in an existing task list.
@dataclass(frozen=True, slots=True)
class CreateTaskInput:
    # TasklistID is the numeric Teamwork task list ID.
    tasklist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tasklistId'})
    # Name is the new task title.
    name: str = ''


setattr(CreateTaskInput, '__module__', 'dex_connectors.teamwork.models')


# UpdateTaskInput replaces a task's title.
@dataclass(frozen=True, slots=True)
class UpdateTaskInput:
    # TaskID is the numeric Teamwork task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # Name is the replacement title.
    name: str = ''


setattr(UpdateTaskInput, '__module__', 'dex_connectors.teamwork.models')


# DeleteTaskInput identifies a task to delete with its subtasks.
@dataclass(frozen=True, slots=True)
class DeleteTaskInput:
    # TaskID is the numeric Teamwork task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})


setattr(DeleteTaskInput, '__module__', 'dex_connectors.teamwork.models')


# DeleteTaskOutput identifies the deleted or already absent task.
@dataclass(frozen=True, slots=True)
class DeleteTaskOutput:
    # ID is the requested task ID.
    id: str = ''


setattr(DeleteTaskOutput, '__module__', 'dex_connectors.teamwork.models')


# ListProjectsInput selects one bounded project page.
@dataclass(frozen=True, slots=True)
class ListProjectsInput:
    # Page is one-based; zero selects the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageSize is from 1 through 500; zero selects 50.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListProjectsInput, '__module__', 'dex_connectors.teamwork.models')


# ProjectSummary excludes project descriptions, client identity, and member data.
@dataclass(frozen=True, slots=True)
class ProjectSummary:
    # ID is the Teamwork project ID.
    id: str = ''
    # Name is the project name.
    name: str = ''
    # Status is the Teamwork project state.
    status: str = ''


setattr(ProjectSummary, '__module__', 'dex_connectors.teamwork.models')


# ProjectPage holds one project page without private project details.
@dataclass(frozen=True, slots=True)
class ProjectPage:
    # Projects are project summaries.
    projects: tuple[ProjectSummary, ...] = ()
    # Page is the requested one-based page.
    page: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'projects', _replace_nil_slices(self.projects, 1))


ProjectPage.__annotations__['projects'] = tuple[ProjectSummary, ...] | None
ProjectPage.__dataclass_fields__['projects'].type = tuple[ProjectSummary, ...] | None
setattr(ProjectPage, '__module__', 'dex_connectors.teamwork.models')


# GetProjectInput identifies one Teamwork project.
@dataclass(frozen=True, slots=True)
class GetProjectInput:
    # ProjectID is the numeric Teamwork project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(GetProjectInput, '__module__', 'dex_connectors.teamwork.models')


# CreateProjectInput names a new project.
@dataclass(frozen=True, slots=True)
class CreateProjectInput:
    # Name is the nonempty project name.
    name: str = ''


setattr(CreateProjectInput, '__module__', 'dex_connectors.teamwork.models')


# ProjectID is the identity returned by a project write.
@dataclass(frozen=True, slots=True)
class ProjectID:
    # ID is the Teamwork project ID.
    id: str = ''


setattr(ProjectID, '__module__', 'dex_connectors.teamwork.models')


# UpdateProjectInput replaces a project's name.
@dataclass(frozen=True, slots=True)
class UpdateProjectInput:
    # ProjectID is the numeric Teamwork project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Name is the replacement project name.
    name: str = ''


setattr(UpdateProjectInput, '__module__', 'dex_connectors.teamwork.models')
