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


# ListChecklistItemsInput selects a checklist and one page of items.
@dataclass(frozen=True, slots=True)
class ListChecklistItemsInput:
    # ChecklistID is the positive parent checklist ID.
    checklist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'checklistId'})
    # Page is one-based; zero selects the first page.
    page: int = 0
    # Items is the positive page size; zero uses the provider default.
    items: int = 0


setattr(ListChecklistItemsInput, '__module__', 'dex_connectors.meistertask.models')


# ChecklistItemSummary contains one checklist item's identity and state.
@dataclass(frozen=True, slots=True)
class ChecklistItemSummary:
    # ID is the positive item ID.
    id: str = ''
    # ChecklistID is the positive parent checklist ID.
    checklist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'checklistId'})
    # Name is the item's visible name.
    name: str = ''
    # Status is 1 actionable or 5 completed.
    status: str = ''


setattr(ChecklistItemSummary, '__module__', 'dex_connectors.meistertask.models')


# ChecklistItemsPage contains one page of checklist identities.
@dataclass(frozen=True, slots=True)
class ChecklistItemsPage:
    # Items are returned in provider order.
    items: tuple[ChecklistItemSummary, ...] = ()
    # Page is the requested one-based page number.
    page: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


ChecklistItemsPage.__annotations__['items'] = tuple[ChecklistItemSummary, ...] | None
ChecklistItemsPage.__dataclass_fields__['items'].type = tuple[ChecklistItemSummary, ...] | None
setattr(ChecklistItemsPage, '__module__', 'dex_connectors.meistertask.models')


# GetChecklistItemInput selects one checklist item.
@dataclass(frozen=True, slots=True)
class GetChecklistItemInput:
    # ChecklistItemID is a positive decimal item ID.
    checklist_item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'checklistItemId'})


setattr(GetChecklistItemInput, '__module__', 'dex_connectors.meistertask.models')


# UpdateChecklistItemInput replaces selected checklist fields.
@dataclass(frozen=True, slots=True)
class UpdateChecklistItemInput:
    # ChecklistItemID is the positive checklist ID returned by MeisterTask.
    checklist_item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'checklistItemId'})
    # Name replaces the checklist name when provided; blank is invalid.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Status sets 1 actionable or 5 completed.
    status: int | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateChecklistItemInput, '__module__', 'dex_connectors.meistertask.models')


# DeleteChecklistItemInput identifies the checklist to remove.
@dataclass(frozen=True, slots=True)
class DeleteChecklistItemInput:
    # ChecklistItemID is a positive decimal checklist ID.
    checklist_item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'checklistItemId'})


setattr(DeleteChecklistItemInput, '__module__', 'dex_connectors.meistertask.models')


# DeletedChecklistItem confirms the requested checklist ID.
@dataclass(frozen=True, slots=True)
class DeletedChecklistItem:
    # ChecklistItemID is the ID submitted for deletion.
    checklist_item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'checklistItemId'})


setattr(DeletedChecklistItem, '__module__', 'dex_connectors.meistertask.models')


# CreateChecklistItemInput names a new checklist.
@dataclass(frozen=True, slots=True)
class CreateChecklistItemInput:
    # ChecklistID is the positive parent checklist ID.
    checklist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'checklistId'})
    # Name is the nonempty checklist name.
    name: str = ''


setattr(CreateChecklistItemInput, '__module__', 'dex_connectors.meistertask.models')


# ListTaskChecklistsInput selects a task and one page of checklists.
@dataclass(frozen=True, slots=True)
class ListTaskChecklistsInput:
    # TaskID is the positive parent task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # Page is one-based; zero selects the first page.
    page: int = 0
    # Items is the positive page size; zero uses the provider default.
    items: int = 0


setattr(ListTaskChecklistsInput, '__module__', 'dex_connectors.meistertask.models')


# ChecklistSummary contains task checklist identity and name.
@dataclass(frozen=True, slots=True)
class ChecklistSummary:
    # ID is the positive checklist ID.
    id: str = ''
    # TaskID is the positive parent task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # Name is the checklist's visible name.
    name: str = ''


setattr(ChecklistSummary, '__module__', 'dex_connectors.meistertask.models')


# TaskChecklistsPage contains one page of checklist identities.
@dataclass(frozen=True, slots=True)
class TaskChecklistsPage:
    # Checklists are returned in provider order.
    checklists: tuple[ChecklistSummary, ...] = ()
    # Page is the requested one-based page number.
    page: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'checklists', _replace_nil_slices(self.checklists, 1))


TaskChecklistsPage.__annotations__['checklists'] = tuple[ChecklistSummary, ...] | None
TaskChecklistsPage.__dataclass_fields__['checklists'].type = tuple[ChecklistSummary, ...] | None
setattr(TaskChecklistsPage, '__module__', 'dex_connectors.meistertask.models')


# GetChecklistInput selects one checklist.
@dataclass(frozen=True, slots=True)
class GetChecklistInput:
    # ChecklistID is a positive decimal checklist ID.
    checklist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'checklistId'})


setattr(GetChecklistInput, '__module__', 'dex_connectors.meistertask.models')


# UpdateChecklistInput replaces selected checklist fields.
@dataclass(frozen=True, slots=True)
class UpdateChecklistInput:
    # ChecklistID is the positive checklist ID returned by MeisterTask.
    checklist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'checklistId'})
    # Name replaces the checklist name when provided; blank is invalid.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateChecklistInput, '__module__', 'dex_connectors.meistertask.models')


# DeleteChecklistInput identifies the checklist to remove.
@dataclass(frozen=True, slots=True)
class DeleteChecklistInput:
    # ChecklistID is a positive decimal checklist ID.
    checklist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'checklistId'})


setattr(DeleteChecklistInput, '__module__', 'dex_connectors.meistertask.models')


# DeletedChecklist confirms the requested checklist ID.
@dataclass(frozen=True, slots=True)
class DeletedChecklist:
    # ChecklistID is the ID submitted for deletion.
    checklist_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'checklistId'})


setattr(DeletedChecklist, '__module__', 'dex_connectors.meistertask.models')


# CreateTaskChecklistInput names a new checklist.
@dataclass(frozen=True, slots=True)
class CreateTaskChecklistInput:
    # TaskID is the positive parent task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # Name is the nonempty checklist name.
    name: str = ''


setattr(CreateTaskChecklistInput, '__module__', 'dex_connectors.meistertask.models')


# ListProjectLabelsInput identifies a project.
@dataclass(frozen=True, slots=True)
class ListProjectLabelsInput:
    # ProjectID is the positive parent project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(ListProjectLabelsInput, '__module__', 'dex_connectors.meistertask.models')


# ProjectLabelSummary identifies one label defined in a project.
@dataclass(frozen=True, slots=True)
class ProjectLabelSummary:
    # ID is the positive label ID.
    id: str = ''
    # ProjectID is the parent project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Name is the label's visible name.
    name: str = ''


setattr(ProjectLabelSummary, '__module__', 'dex_connectors.meistertask.models')


# ProjectLabels contains labels defined in one project.
@dataclass(frozen=True, slots=True)
class ProjectLabels:
    # Labels are returned in provider order.
    labels: tuple[ProjectLabelSummary, ...] = ()
    # ProjectID is the requested parent project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'labels', _replace_nil_slices(self.labels, 1))


ProjectLabels.__annotations__['labels'] = tuple[ProjectLabelSummary, ...] | None
ProjectLabels.__dataclass_fields__['labels'].type = tuple[ProjectLabelSummary, ...] | None
setattr(ProjectLabels, '__module__', 'dex_connectors.meistertask.models')


# ListTaskLabelsInput identifies a task.
@dataclass(frozen=True, slots=True)
class ListTaskLabelsInput:
    # TaskID is the positive parent task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})


setattr(ListTaskLabelsInput, '__module__', 'dex_connectors.meistertask.models')


# TaskLabelSummary identifies one label attachment.
@dataclass(frozen=True, slots=True)
class TaskLabelSummary:
    # ID is the positive task-label attachment ID.
    id: str = ''
    # TaskID is the parent task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # LabelID is the attached project label ID.
    label_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'labelId'})


setattr(TaskLabelSummary, '__module__', 'dex_connectors.meistertask.models')


# TaskLabels contains one task's label attachments.
@dataclass(frozen=True, slots=True)
class TaskLabels:
    # Labels are returned in provider order.
    labels: tuple[TaskLabelSummary, ...] = ()
    # TaskID is the requested parent task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'labels', _replace_nil_slices(self.labels, 1))


TaskLabels.__annotations__['labels'] = tuple[TaskLabelSummary, ...] | None
TaskLabels.__dataclass_fields__['labels'].type = tuple[TaskLabelSummary, ...] | None
setattr(TaskLabels, '__module__', 'dex_connectors.meistertask.models')


# RemoveTaskLabelInput identifies the attachment to remove.
@dataclass(frozen=True, slots=True)
class RemoveTaskLabelInput:
    # TaskLabelID is a positive decimal attachment ID.
    task_label_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskLabelId'})


setattr(RemoveTaskLabelInput, '__module__', 'dex_connectors.meistertask.models')


# RemovedTaskLabel confirms the requested attachment ID.
@dataclass(frozen=True, slots=True)
class RemovedTaskLabel:
    # TaskLabelID is the ID submitted for deletion.
    task_label_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskLabelId'})


setattr(RemovedTaskLabel, '__module__', 'dex_connectors.meistertask.models')


# AddTaskLabelInput attaches one project label to a task.
@dataclass(frozen=True, slots=True)
class AddTaskLabelInput:
    # TaskID is the positive parent task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # LabelID is the positive project label ID.
    label_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'labelId'})


setattr(AddTaskLabelInput, '__module__', 'dex_connectors.meistertask.models')


# ListCommentsInput selects a task and one page of comments.
@dataclass(frozen=True, slots=True)
class ListCommentsInput:
    # TaskID is the positive parent task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # Page is one-based; zero selects the first page.
    page: int = 0
    # Items is the positive page size; zero uses the provider default.
    items: int = 0


setattr(ListCommentsInput, '__module__', 'dex_connectors.meistertask.models')


# CommentSummary contains non-secret comment identity and attribution.
@dataclass(frozen=True, slots=True)
class CommentSummary:
    # ID is the positive comment ID.
    id: str = ''
    # TaskID is the positive parent task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # PersonID is the positive author ID.
    person_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'personId'})


setattr(CommentSummary, '__module__', 'dex_connectors.meistertask.models')


# CommentsPage contains one page of comment identities.
@dataclass(frozen=True, slots=True)
class CommentsPage:
    # Comments are returned in provider order.
    comments: tuple[CommentSummary, ...] = ()
    # Page is the requested one-based page number.
    page: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'comments', _replace_nil_slices(self.comments, 1))


CommentsPage.__annotations__['comments'] = tuple[CommentSummary, ...] | None
CommentsPage.__dataclass_fields__['comments'].type = tuple[CommentSummary, ...] | None
setattr(CommentsPage, '__module__', 'dex_connectors.meistertask.models')


# GetCommentInput selects one comment.
@dataclass(frozen=True, slots=True)
class GetCommentInput:
    # CommentID is a positive decimal comment ID.
    comment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'commentId'})


setattr(GetCommentInput, '__module__', 'dex_connectors.meistertask.models')


# DeleteCommentInput identifies the comment to remove.
@dataclass(frozen=True, slots=True)
class DeleteCommentInput:
    # CommentID is a positive decimal comment ID.
    comment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'commentId'})


setattr(DeleteCommentInput, '__module__', 'dex_connectors.meistertask.models')


# DeletedComment confirms the requested comment ID.
@dataclass(frozen=True, slots=True)
class DeletedComment:
    # CommentID is the ID submitted for deletion.
    comment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'commentId'})


setattr(DeletedComment, '__module__', 'dex_connectors.meistertask.models')


# CreateCommentInput adds Markdown text to one task.
@dataclass(frozen=True, slots=True)
class CreateCommentInput:
    # TaskID is the positive parent task ID.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # Text is the nonempty Markdown comment text.
    text: str = ''


setattr(CreateCommentInput, '__module__', 'dex_connectors.meistertask.models')


# ListSectionsInput selects one page of sections.
@dataclass(frozen=True, slots=True)
class ListSectionsInput:
    # Page is one-based; zero selects the first page.
    page: int = 0
    # Items is the positive page size; zero uses the provider default.
    items: int = 0
    # Status is active, trashed, or all; blank uses active.
    status: str = ''


setattr(ListSectionsInput, '__module__', 'dex_connectors.meistertask.models')


# SectionSummary contains the non-secret section identity and status.
@dataclass(frozen=True, slots=True)
class SectionSummary:
    # ID is the positive MeisterTask section ID.
    id: str = ''
    # Name is the section name.
    name: str = ''
    # Status is the provider's decimal status code.
    status: str = ''
    # ProjectID is the positive parent project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(SectionSummary, '__module__', 'dex_connectors.meistertask.models')


# SectionsPage contains one ordered page of section summaries.
@dataclass(frozen=True, slots=True)
class SectionsPage:
    # Sections are the sections visible to the token owner.
    sections: tuple[SectionSummary, ...] = ()
    # Page is the requested one-based page number.
    page: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'sections', _replace_nil_slices(self.sections, 1))


SectionsPage.__annotations__['sections'] = tuple[SectionSummary, ...] | None
SectionsPage.__dataclass_fields__['sections'].type = tuple[SectionSummary, ...] | None
setattr(SectionsPage, '__module__', 'dex_connectors.meistertask.models')


# GetSectionInput identifies one section.
@dataclass(frozen=True, slots=True)
class GetSectionInput:
    # SectionID is a positive decimal ID from MeisterTask Sections.
    section_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'sectionId'})


setattr(GetSectionInput, '__module__', 'dex_connectors.meistertask.models')


# UpdateSectionInput replaces selected section fields.
@dataclass(frozen=True, slots=True)
class UpdateSectionInput:
    # SectionID is the positive section ID returned by MeisterTask.
    section_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'sectionId'})
    # Name replaces the section name when provided; blank is invalid.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Status is 1 active or 2 trashed.
    status: int | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateSectionInput, '__module__', 'dex_connectors.meistertask.models')


# CreateSectionInput names a new section.
@dataclass(frozen=True, slots=True)
class CreateSectionInput:
    # ProjectID is the positive parent project ID.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Name is the nonempty section name.
    name: str = ''


setattr(CreateSectionInput, '__module__', 'dex_connectors.meistertask.models')


# ListProjectsInput selects one page of projects.
@dataclass(frozen=True, slots=True)
class ListProjectsInput:
    # Page is one-based; zero selects the first page.
    page: int = 0
    # Items is the positive page size; zero uses the provider default.
    items: int = 0
    # Status is active, archived, or all; blank uses active.
    status: str = ''


setattr(ListProjectsInput, '__module__', 'dex_connectors.meistertask.models')


# ProjectSummary contains the non-secret project identity and status.
@dataclass(frozen=True, slots=True)
class ProjectSummary:
    # ID is the positive MeisterTask project ID.
    id: str = ''
    # Name is the project name.
    name: str = ''
    # Status is the provider's decimal status code.
    status: str = ''


setattr(ProjectSummary, '__module__', 'dex_connectors.meistertask.models')


# ProjectsPage contains one ordered page of project summaries.
@dataclass(frozen=True, slots=True)
class ProjectsPage:
    # Projects are the projects visible to the token owner.
    projects: tuple[ProjectSummary, ...] = ()
    # Page is the requested one-based page number.
    page: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'projects', _replace_nil_slices(self.projects, 1))


ProjectsPage.__annotations__['projects'] = tuple[ProjectSummary, ...] | None
ProjectsPage.__dataclass_fields__['projects'].type = tuple[ProjectSummary, ...] | None
setattr(ProjectsPage, '__module__', 'dex_connectors.meistertask.models')


# GetProjectInput identifies one project.
@dataclass(frozen=True, slots=True)
class GetProjectInput:
    # ProjectID is a positive decimal ID from MeisterTask Projects.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(GetProjectInput, '__module__', 'dex_connectors.meistertask.models')


# UpdateProjectInput replaces selected project fields.
@dataclass(frozen=True, slots=True)
class UpdateProjectInput:
    # ProjectID is the positive project ID returned by MeisterTask.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})
    # Name replaces the project name when provided; blank is invalid.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Notes replaces the description; blank clears it.
    notes: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Status is 1 active, 4 trashed, or 5 archived.
    status: int | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateProjectInput, '__module__', 'dex_connectors.meistertask.models')


# CreateProjectInput names a new project.
@dataclass(frozen=True, slots=True)
class CreateProjectInput:
    # Name is the nonempty project name.
    name: str = ''
    # Notes is optional plain-text project detail; blank omits it.
    notes: str = ''


setattr(CreateProjectInput, '__module__', 'dex_connectors.meistertask.models')


# ListTasksInput selects one page from the MeisterTask tasks collection.
@dataclass(frozen=True, slots=True)
class ListTasksInput:
    # Page is the positive one-based page number; zero selects the first page.
    page: int = 0
    # Items is the positive maximum number of tasks in a page; zero uses the provider default.
    items: int = 0
    # Status filters by open, completed, completed_archived, or trashed; blank includes all statuses.
    status: str = ''


setattr(ListTasksInput, '__module__', 'dex_connectors.meistertask.models')


# TaskSummary contains the task's ID, name, and numeric status code.
@dataclass(frozen=True, slots=True)
class TaskSummary:
    # ID is the MeisterTask task ID.
    id: str = ''
    # Name is the task name.
    name: str = ''
    # Status is MeisterTask's numeric status code represented as decimal text.
    status: str = ''


setattr(TaskSummary, '__module__', 'dex_connectors.meistertask.models')


# TasksPage contains one requested page of public task summaries.
@dataclass(frozen=True, slots=True)
class TasksPage:
    # Tasks is the ordered set of tasks in this response.
    tasks: tuple[TaskSummary, ...] = ()
    # Page is the requested one-based page number.
    page: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'tasks', _replace_nil_slices(self.tasks, 1))


TasksPage.__annotations__['tasks'] = tuple[TaskSummary, ...] | None
TasksPage.__dataclass_fields__['tasks'].type = tuple[TaskSummary, ...] | None
setattr(TasksPage, '__module__', 'dex_connectors.meistertask.models')


# GetTaskInput selects a task by its non-secret MeisterTask ID.
@dataclass(frozen=True, slots=True)
class GetTaskInput:
    # TaskID is the ID shown in MeisterTask Tasks or returned by the API.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})


setattr(GetTaskInput, '__module__', 'dex_connectors.meistertask.models')


# UpdateTaskInput sets selected task fields to absolute values.
@dataclass(frozen=True, slots=True)
class UpdateTaskInput:
    # TaskID is the positive task ID returned by MeisterTask.
    task_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'taskId'})
    # Name replaces the task name when provided; an empty name is invalid.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Notes replaces task notes when provided; an empty string clears them.
    notes: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Status sets 1 open, 2 completed, 8 trashed, or 18 completed and archived.
    status: int | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # AssignedToID replaces the assignee with a positive person ID.
    assigned_to_id: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'assignedToId', 'dex_json_omit_default': True})
    # SectionID moves the task to a positive destination section ID.
    section_id: int | None = _dataclass_field(default=None, metadata={'dex_json_name': 'sectionId', 'dex_json_omit_default': True})
    # Due replaces the due date with an RFC 3339 timestamp.
    due: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateTaskInput, '__module__', 'dex_connectors.meistertask.models')


# CreateTaskInput names a task and its parent section.
@dataclass(frozen=True, slots=True)
class CreateTaskInput:
    # SectionID is the positive section ID from MeisterTask.
    section_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'sectionId'})
    # Name is the nonempty new task name.
    name: str = ''
    # Notes is optional plain-text task detail; blank creates no notes.
    notes: str = ''


setattr(CreateTaskInput, '__module__', 'dex_connectors.meistertask.models')
