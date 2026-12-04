# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ADD_TASK_LABEL_DEFINITION, CREATE_CHECKLIST_ITEM_DEFINITION, CREATE_COMMENT_DEFINITION, CREATE_PROJECT_DEFINITION, CREATE_SECTION_DEFINITION, CREATE_TASK_CHECKLIST_DEFINITION, CREATE_TASK_DEFINITION, DELETE_CHECKLIST_DEFINITION, DELETE_CHECKLIST_ITEM_DEFINITION, DELETE_COMMENT_DEFINITION, GET_CHECKLIST_DEFINITION, GET_CHECKLIST_ITEM_DEFINITION, GET_COMMENT_DEFINITION, GET_PROJECT_DEFINITION, GET_SECTION_DEFINITION, GET_TASK_DEFINITION, LIST_CHECKLIST_ITEMS_DEFINITION, LIST_COMMENTS_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_PROJECT_LABELS_DEFINITION, LIST_SECTIONS_DEFINITION, LIST_TASKS_DEFINITION, LIST_TASK_CHECKLISTS_DEFINITION, LIST_TASK_LABELS_DEFINITION, REMOVE_TASK_LABEL_DEFINITION, UPDATE_CHECKLIST_DEFINITION, UPDATE_CHECKLIST_ITEM_DEFINITION, UPDATE_PROJECT_DEFINITION, UPDATE_SECTION_DEFINITION, UPDATE_TASK_DEFINITION
from ..models import AddTaskLabelInput, ChecklistItemSummary, ChecklistItemsPage, ChecklistSummary, CommentSummary, CommentsPage, CreateChecklistItemInput, CreateCommentInput, CreateProjectInput, CreateSectionInput, CreateTaskChecklistInput, CreateTaskInput, DeleteChecklistInput, DeleteChecklistItemInput, DeleteCommentInput, DeletedChecklist, DeletedChecklistItem, DeletedComment, GetChecklistInput, GetChecklistItemInput, GetCommentInput, GetProjectInput, GetSectionInput, GetTaskInput, ListChecklistItemsInput, ListCommentsInput, ListProjectLabelsInput, ListProjectsInput, ListSectionsInput, ListTaskChecklistsInput, ListTaskLabelsInput, ListTasksInput, ProjectLabels, ProjectSummary, ProjectsPage, RemoveTaskLabelInput, RemovedTaskLabel, SectionSummary, SectionsPage, TaskChecklistsPage, TaskLabelSummary, TaskLabels, TaskSummary, TasksPage, UpdateChecklistInput, UpdateChecklistItemInput, UpdateProjectInput, UpdateSectionInput, UpdateTaskInput

class Connection:

    __slots__ = ('_list_checklist_items', '_get_checklist_item', '_update_checklist_item', '_delete_checklist_item', '_create_checklist_item', '_list_task_checklists', '_get_checklist', '_update_checklist', '_delete_checklist', '_create_task_checklist', '_list_project_labels', '_list_task_labels', '_remove_task_label', '_add_task_label', '_list_comments', '_get_comment', '_delete_comment', '_create_comment', '_list_sections', '_get_section', '_update_section', '_create_section', '_list_projects', '_get_project', '_update_project', '_create_project', '_list_tasks', '_get_task', '_update_task', '_create_task', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_checklist_items: Query[ListChecklistItemsInput, ChecklistItemsPage],
        get_checklist_item: Query[GetChecklistItemInput, ChecklistItemSummary],
        update_checklist_item: Mutation[UpdateChecklistItemInput, ChecklistItemSummary],
        delete_checklist_item: Mutation[DeleteChecklistItemInput, DeletedChecklistItem],
        create_checklist_item: Mutation[CreateChecklistItemInput, ChecklistItemSummary],
        list_task_checklists: Query[ListTaskChecklistsInput, TaskChecklistsPage],
        get_checklist: Query[GetChecklistInput, ChecklistSummary],
        update_checklist: Mutation[UpdateChecklistInput, ChecklistSummary],
        delete_checklist: Mutation[DeleteChecklistInput, DeletedChecklist],
        create_task_checklist: Mutation[CreateTaskChecklistInput, ChecklistSummary],
        list_project_labels: Query[ListProjectLabelsInput, ProjectLabels],
        list_task_labels: Query[ListTaskLabelsInput, TaskLabels],
        remove_task_label: Mutation[RemoveTaskLabelInput, RemovedTaskLabel],
        add_task_label: Mutation[AddTaskLabelInput, TaskLabelSummary],
        list_comments: Query[ListCommentsInput, CommentsPage],
        get_comment: Query[GetCommentInput, CommentSummary],
        delete_comment: Mutation[DeleteCommentInput, DeletedComment],
        create_comment: Mutation[CreateCommentInput, CommentSummary],
        list_sections: Query[ListSectionsInput, SectionsPage],
        get_section: Query[GetSectionInput, SectionSummary],
        update_section: Mutation[UpdateSectionInput, SectionSummary],
        create_section: Mutation[CreateSectionInput, SectionSummary],
        list_projects: Query[ListProjectsInput, ProjectsPage],
        get_project: Query[GetProjectInput, ProjectSummary],
        update_project: Mutation[UpdateProjectInput, ProjectSummary],
        create_project: Mutation[CreateProjectInput, ProjectSummary],
        list_tasks: Query[ListTasksInput, TasksPage],
        get_task: Query[GetTaskInput, TaskSummary],
        update_task: Mutation[UpdateTaskInput, TaskSummary],
        create_task: Mutation[CreateTaskInput, TaskSummary],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_checklist_items is None or get_checklist_item is None or update_checklist_item is None or delete_checklist_item is None or create_checklist_item is None or list_task_checklists is None or get_checklist is None or update_checklist is None or delete_checklist is None or create_task_checklist is None or list_project_labels is None or list_task_labels is None or remove_task_label is None or add_task_label is None or list_comments is None or get_comment is None or delete_comment is None or create_comment is None or list_sections is None or get_section is None or update_section is None or create_section is None or list_projects is None or get_project is None or update_project is None or create_project is None or list_tasks is None or get_task is None or update_task is None or create_task is None:
            raise ValueError("MeisterTask connection provider and operations are required")
        if list_checklist_items.definition().operation != LIST_CHECKLIST_ITEMS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_checklist_item.definition().operation != GET_CHECKLIST_ITEM_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if update_checklist_item.definition().operation != UPDATE_CHECKLIST_ITEM_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if delete_checklist_item.definition().operation != DELETE_CHECKLIST_ITEM_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if create_checklist_item.definition().operation != CREATE_CHECKLIST_ITEM_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_task_checklists.definition().operation != LIST_TASK_CHECKLISTS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_checklist.definition().operation != GET_CHECKLIST_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if update_checklist.definition().operation != UPDATE_CHECKLIST_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if delete_checklist.definition().operation != DELETE_CHECKLIST_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if create_task_checklist.definition().operation != CREATE_TASK_CHECKLIST_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_project_labels.definition().operation != LIST_PROJECT_LABELS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_task_labels.definition().operation != LIST_TASK_LABELS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if remove_task_label.definition().operation != REMOVE_TASK_LABEL_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if add_task_label.definition().operation != ADD_TASK_LABEL_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_comments.definition().operation != LIST_COMMENTS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_comment.definition().operation != GET_COMMENT_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if delete_comment.definition().operation != DELETE_COMMENT_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if create_comment.definition().operation != CREATE_COMMENT_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_sections.definition().operation != LIST_SECTIONS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_section.definition().operation != GET_SECTION_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if update_section.definition().operation != UPDATE_SECTION_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if create_section.definition().operation != CREATE_SECTION_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_projects.definition().operation != LIST_PROJECTS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_project.definition().operation != GET_PROJECT_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if update_project.definition().operation != UPDATE_PROJECT_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if create_project.definition().operation != CREATE_PROJECT_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_tasks.definition().operation != LIST_TASKS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_task.definition().operation != GET_TASK_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if update_task.definition().operation != UPDATE_TASK_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if create_task.definition().operation != CREATE_TASK_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        self.reference = reference
        self._list_checklist_items = list_checklist_items
        self._get_checklist_item = get_checklist_item
        self._update_checklist_item = update_checklist_item
        self._delete_checklist_item = delete_checklist_item
        self._create_checklist_item = create_checklist_item
        self._list_task_checklists = list_task_checklists
        self._get_checklist = get_checklist
        self._update_checklist = update_checklist
        self._delete_checklist = delete_checklist
        self._create_task_checklist = create_task_checklist
        self._list_project_labels = list_project_labels
        self._list_task_labels = list_task_labels
        self._remove_task_label = remove_task_label
        self._add_task_label = add_task_label
        self._list_comments = list_comments
        self._get_comment = get_comment
        self._delete_comment = delete_comment
        self._create_comment = create_comment
        self._list_sections = list_sections
        self._get_section = get_section
        self._update_section = update_section
        self._create_section = create_section
        self._list_projects = list_projects
        self._get_project = get_project
        self._update_project = update_project
        self._create_project = create_project
        self._list_tasks = list_tasks
        self._get_task = get_task
        self._update_task = update_task
        self._create_task = create_task
        self._client = client

    def list_checklist_items(self) -> Query[ListChecklistItemsInput, ChecklistItemsPage]:
        return self._list_checklist_items

    def get_checklist_item(self) -> Query[GetChecklistItemInput, ChecklistItemSummary]:
        return self._get_checklist_item

    def update_checklist_item(self) -> Mutation[UpdateChecklistItemInput, ChecklistItemSummary]:
        return self._update_checklist_item

    def delete_checklist_item(self) -> Mutation[DeleteChecklistItemInput, DeletedChecklistItem]:
        return self._delete_checklist_item

    def create_checklist_item(self) -> Mutation[CreateChecklistItemInput, ChecklistItemSummary]:
        return self._create_checklist_item

    def list_task_checklists(self) -> Query[ListTaskChecklistsInput, TaskChecklistsPage]:
        return self._list_task_checklists

    def get_checklist(self) -> Query[GetChecklistInput, ChecklistSummary]:
        return self._get_checklist

    def update_checklist(self) -> Mutation[UpdateChecklistInput, ChecklistSummary]:
        return self._update_checklist

    def delete_checklist(self) -> Mutation[DeleteChecklistInput, DeletedChecklist]:
        return self._delete_checklist

    def create_task_checklist(self) -> Mutation[CreateTaskChecklistInput, ChecklistSummary]:
        return self._create_task_checklist

    def list_project_labels(self) -> Query[ListProjectLabelsInput, ProjectLabels]:
        return self._list_project_labels

    def list_task_labels(self) -> Query[ListTaskLabelsInput, TaskLabels]:
        return self._list_task_labels

    def remove_task_label(self) -> Mutation[RemoveTaskLabelInput, RemovedTaskLabel]:
        return self._remove_task_label

    def add_task_label(self) -> Mutation[AddTaskLabelInput, TaskLabelSummary]:
        return self._add_task_label

    def list_comments(self) -> Query[ListCommentsInput, CommentsPage]:
        return self._list_comments

    def get_comment(self) -> Query[GetCommentInput, CommentSummary]:
        return self._get_comment

    def delete_comment(self) -> Mutation[DeleteCommentInput, DeletedComment]:
        return self._delete_comment

    def create_comment(self) -> Mutation[CreateCommentInput, CommentSummary]:
        return self._create_comment

    def list_sections(self) -> Query[ListSectionsInput, SectionsPage]:
        return self._list_sections

    def get_section(self) -> Query[GetSectionInput, SectionSummary]:
        return self._get_section

    def update_section(self) -> Mutation[UpdateSectionInput, SectionSummary]:
        return self._update_section

    def create_section(self) -> Mutation[CreateSectionInput, SectionSummary]:
        return self._create_section

    def list_projects(self) -> Query[ListProjectsInput, ProjectsPage]:
        return self._list_projects

    def get_project(self) -> Query[GetProjectInput, ProjectSummary]:
        return self._get_project

    def update_project(self) -> Mutation[UpdateProjectInput, ProjectSummary]:
        return self._update_project

    def create_project(self) -> Mutation[CreateProjectInput, ProjectSummary]:
        return self._create_project

    def list_tasks(self) -> Query[ListTasksInput, TasksPage]:
        return self._list_tasks

    def get_task(self) -> Query[GetTaskInput, TaskSummary]:
        return self._get_task

    def update_task(self) -> Mutation[UpdateTaskInput, TaskSummary]:
        return self._update_task

    def create_task(self) -> Mutation[CreateTaskInput, TaskSummary]:
        return self._create_task

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "meistertask.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("MeisterTask connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.meistertask.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("MeisterTask client is required")
    return Connection(reference, client.list_checklist_items(), client.get_checklist_item(), client.update_checklist_item(), client.delete_checklist_item(), client.create_checklist_item(), client.list_task_checklists(), client.get_checklist(), client.update_checklist(), client.delete_checklist(), client.create_task_checklist(), client.list_project_labels(), client.list_task_labels(), client.remove_task_label(), client.add_task_label(), client.list_comments(), client.get_comment(), client.delete_comment(), client.create_comment(), client.list_sections(), client.get_section(), client.update_section(), client.create_section(), client.list_projects(), client.get_project(), client.update_project(), client.create_project(), client.list_tasks(), client.get_task(), client.update_task(), client.create_task(), client)

setattr(new_connection, '__module__', 'dex_connectors.meistertask.connection')


def new_connection_with_operations(
    list_checklist_items: Query[ListChecklistItemsInput, ChecklistItemsPage],
    get_checklist_item: Query[GetChecklistItemInput, ChecklistItemSummary],
    update_checklist_item: Mutation[UpdateChecklistItemInput, ChecklistItemSummary],
    delete_checklist_item: Mutation[DeleteChecklistItemInput, DeletedChecklistItem],
    create_checklist_item: Mutation[CreateChecklistItemInput, ChecklistItemSummary],
    list_task_checklists: Query[ListTaskChecklistsInput, TaskChecklistsPage],
    get_checklist: Query[GetChecklistInput, ChecklistSummary],
    update_checklist: Mutation[UpdateChecklistInput, ChecklistSummary],
    delete_checklist: Mutation[DeleteChecklistInput, DeletedChecklist],
    create_task_checklist: Mutation[CreateTaskChecklistInput, ChecklistSummary],
    list_project_labels: Query[ListProjectLabelsInput, ProjectLabels],
    list_task_labels: Query[ListTaskLabelsInput, TaskLabels],
    remove_task_label: Mutation[RemoveTaskLabelInput, RemovedTaskLabel],
    add_task_label: Mutation[AddTaskLabelInput, TaskLabelSummary],
    list_comments: Query[ListCommentsInput, CommentsPage],
    get_comment: Query[GetCommentInput, CommentSummary],
    delete_comment: Mutation[DeleteCommentInput, DeletedComment],
    create_comment: Mutation[CreateCommentInput, CommentSummary],
    list_sections: Query[ListSectionsInput, SectionsPage],
    get_section: Query[GetSectionInput, SectionSummary],
    update_section: Mutation[UpdateSectionInput, SectionSummary],
    create_section: Mutation[CreateSectionInput, SectionSummary],
    list_projects: Query[ListProjectsInput, ProjectsPage],
    get_project: Query[GetProjectInput, ProjectSummary],
    update_project: Mutation[UpdateProjectInput, ProjectSummary],
    create_project: Mutation[CreateProjectInput, ProjectSummary],
    list_tasks: Query[ListTasksInput, TasksPage],
    get_task: Query[GetTaskInput, TaskSummary],
    update_task: Mutation[UpdateTaskInput, TaskSummary],
    create_task: Mutation[CreateTaskInput, TaskSummary],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_checklist_items, get_checklist_item, update_checklist_item, delete_checklist_item, create_checklist_item, list_task_checklists, get_checklist, update_checklist, delete_checklist, create_task_checklist, list_project_labels, list_task_labels, remove_task_label, add_task_label, list_comments, get_comment, delete_comment, create_comment, list_sections, get_section, update_section, create_section, list_projects, get_project, update_project, create_project, list_tasks, get_task, update_task, create_task)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.meistertask.connection')


class CredentialMaterialError(ValueError):
    "Stored MeisterTask credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("MeisterTask stored credential does not match the connector credential fields")
        if set(material) - set(('api_token',)):
            raise CredentialMaterialError("MeisterTask stored credential does not match the connector credential fields")
        api_token = material.get("api_token")
        if api_token is not None and not (isinstance(api_token, str)):
            raise CredentialMaterialError("MeisterTask credential api_token has an invalid type")
        if not api_token:
            raise CredentialMaterialError("MeisterTask credential api_token is required")
        return Credentials(SecretString(api_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("MeisterTask connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("MeisterTask project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("MeisterTask project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.meistertask.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("MeisterTask configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("MeisterTask configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("MeisterTask configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("MeisterTask configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
