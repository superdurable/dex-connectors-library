# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_CHECKLIST_DEFINITION, GET_CHECKLIST_ITEM_DEFINITION, GET_COMMENT_DEFINITION, GET_PROJECT_DEFINITION, GET_SECTION_DEFINITION, GET_TASK_DEFINITION, LIST_CHECKLIST_ITEMS_DEFINITION, LIST_COMMENTS_DEFINITION, LIST_PROJECTS_DEFINITION, LIST_PROJECT_LABELS_DEFINITION, LIST_SECTIONS_DEFINITION, LIST_TASKS_DEFINITION, LIST_TASK_CHECKLISTS_DEFINITION, LIST_TASK_LABELS_DEFINITION
from ..models import ChecklistItemSummary, ChecklistItemsPage, ChecklistSummary, CommentSummary, CommentsPage, GetChecklistInput, GetChecklistItemInput, GetCommentInput, GetProjectInput, GetSectionInput, GetTaskInput, ListChecklistItemsInput, ListCommentsInput, ListProjectLabelsInput, ListProjectsInput, ListSectionsInput, ListTaskChecklistsInput, ListTaskLabelsInput, ListTasksInput, ProjectLabels, ProjectSummary, ProjectsPage, SectionSummary, SectionsPage, TaskChecklistsPage, TaskLabels, TaskSummary, TasksPage

class Connection:

    __slots__ = ('_list_checklist_items', '_get_checklist_item', '_list_task_checklists', '_get_checklist', '_list_project_labels', '_list_task_labels', '_list_comments', '_get_comment', '_list_sections', '_get_section', '_list_projects', '_get_project', '_list_tasks', '_get_task', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_checklist_items: Query[ListChecklistItemsInput, ChecklistItemsPage],
        get_checklist_item: Query[GetChecklistItemInput, ChecklistItemSummary],
        list_task_checklists: Query[ListTaskChecklistsInput, TaskChecklistsPage],
        get_checklist: Query[GetChecklistInput, ChecklistSummary],
        list_project_labels: Query[ListProjectLabelsInput, ProjectLabels],
        list_task_labels: Query[ListTaskLabelsInput, TaskLabels],
        list_comments: Query[ListCommentsInput, CommentsPage],
        get_comment: Query[GetCommentInput, CommentSummary],
        list_sections: Query[ListSectionsInput, SectionsPage],
        get_section: Query[GetSectionInput, SectionSummary],
        list_projects: Query[ListProjectsInput, ProjectsPage],
        get_project: Query[GetProjectInput, ProjectSummary],
        list_tasks: Query[ListTasksInput, TasksPage],
        get_task: Query[GetTaskInput, TaskSummary],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_checklist_items is None or get_checklist_item is None or list_task_checklists is None or get_checklist is None or list_project_labels is None or list_task_labels is None or list_comments is None or get_comment is None or list_sections is None or get_section is None or list_projects is None or get_project is None or list_tasks is None or get_task is None:
            raise ValueError("MeisterTask connection provider and operations are required")
        if list_checklist_items.definition().operation != LIST_CHECKLIST_ITEMS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_checklist_item.definition().operation != GET_CHECKLIST_ITEM_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_task_checklists.definition().operation != LIST_TASK_CHECKLISTS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_checklist.definition().operation != GET_CHECKLIST_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_project_labels.definition().operation != LIST_PROJECT_LABELS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_task_labels.definition().operation != LIST_TASK_LABELS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_comments.definition().operation != LIST_COMMENTS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_comment.definition().operation != GET_COMMENT_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_sections.definition().operation != LIST_SECTIONS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_section.definition().operation != GET_SECTION_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_projects.definition().operation != LIST_PROJECTS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_project.definition().operation != GET_PROJECT_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if list_tasks.definition().operation != LIST_TASKS_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        if get_task.definition().operation != GET_TASK_DEFINITION.operation:
            raise ValueError("MeisterTask connection operation identity differs")
        self.reference = reference
        self._list_checklist_items = list_checklist_items
        self._get_checklist_item = get_checklist_item
        self._list_task_checklists = list_task_checklists
        self._get_checklist = get_checklist
        self._list_project_labels = list_project_labels
        self._list_task_labels = list_task_labels
        self._list_comments = list_comments
        self._get_comment = get_comment
        self._list_sections = list_sections
        self._get_section = get_section
        self._list_projects = list_projects
        self._get_project = get_project
        self._list_tasks = list_tasks
        self._get_task = get_task
        self._client = client

    def list_checklist_items(self) -> Query[ListChecklistItemsInput, ChecklistItemsPage]:
        return self._list_checklist_items

    def get_checklist_item(self) -> Query[GetChecklistItemInput, ChecklistItemSummary]:
        return self._get_checklist_item

    def list_task_checklists(self) -> Query[ListTaskChecklistsInput, TaskChecklistsPage]:
        return self._list_task_checklists

    def get_checklist(self) -> Query[GetChecklistInput, ChecklistSummary]:
        return self._get_checklist

    def list_project_labels(self) -> Query[ListProjectLabelsInput, ProjectLabels]:
        return self._list_project_labels

    def list_task_labels(self) -> Query[ListTaskLabelsInput, TaskLabels]:
        return self._list_task_labels

    def list_comments(self) -> Query[ListCommentsInput, CommentsPage]:
        return self._list_comments

    def get_comment(self) -> Query[GetCommentInput, CommentSummary]:
        return self._get_comment

    def list_sections(self) -> Query[ListSectionsInput, SectionsPage]:
        return self._list_sections

    def get_section(self) -> Query[GetSectionInput, SectionSummary]:
        return self._get_section

    def list_projects(self) -> Query[ListProjectsInput, ProjectsPage]:
        return self._list_projects

    def get_project(self) -> Query[GetProjectInput, ProjectSummary]:
        return self._get_project

    def list_tasks(self) -> Query[ListTasksInput, TasksPage]:
        return self._list_tasks

    def get_task(self) -> Query[GetTaskInput, TaskSummary]:
        return self._get_task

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
    return Connection(reference, client.list_checklist_items(), client.get_checklist_item(), client.list_task_checklists(), client.get_checklist(), client.list_project_labels(), client.list_task_labels(), client.list_comments(), client.get_comment(), client.list_sections(), client.get_section(), client.list_projects(), client.get_project(), client.list_tasks(), client.get_task(), client)

setattr(new_connection, '__module__', 'dex_connectors.meistertask.connection')


def new_connection_with_operations(
    list_checklist_items: Query[ListChecklistItemsInput, ChecklistItemsPage],
    get_checklist_item: Query[GetChecklistItemInput, ChecklistItemSummary],
    list_task_checklists: Query[ListTaskChecklistsInput, TaskChecklistsPage],
    get_checklist: Query[GetChecklistInput, ChecklistSummary],
    list_project_labels: Query[ListProjectLabelsInput, ProjectLabels],
    list_task_labels: Query[ListTaskLabelsInput, TaskLabels],
    list_comments: Query[ListCommentsInput, CommentsPage],
    get_comment: Query[GetCommentInput, CommentSummary],
    list_sections: Query[ListSectionsInput, SectionsPage],
    get_section: Query[GetSectionInput, SectionSummary],
    list_projects: Query[ListProjectsInput, ProjectsPage],
    get_project: Query[GetProjectInput, ProjectSummary],
    list_tasks: Query[ListTasksInput, TasksPage],
    get_task: Query[GetTaskInput, TaskSummary],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_checklist_items, get_checklist_item, list_task_checklists, get_checklist, list_project_labels, list_task_labels, list_comments, get_comment, list_sections, get_section, list_projects, get_project, list_tasks, get_task)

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
