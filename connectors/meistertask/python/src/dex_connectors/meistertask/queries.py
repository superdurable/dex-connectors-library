# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""MeisterTask resource queries with Go-compatible provider validation."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import TYPE_CHECKING, Generic, TypeVar
from urllib.parse import urlencode

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt

from . import models
from ._generated import definitions
from .client import _valid_task_id

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Item = TypeVar("_Item")


class _ResourceQuery(Generic[_Input, _Output]):
    def __init__(
        self, client: Client, definition: QueryDefinition, empty: Callable[[], _Output], branch: str
    ) -> None:
        self._client = client
        self._definition = definition
        self._empty = empty
        self._branch = branch

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return self._definition

    async def _read(
        self, call: Call, path: str, decode: Callable[[object], _Output]
    ) -> QueryAttempt[_Output]:
        if not path:
            return self._terminal("defect", FailureKind.VALIDATION, "MeisterTask query input is invalid")
        exchange = await self._client._get_path(call, path)
        if exchange.error == "credential":
            return self._terminal(
                "defect", FailureKind.AUTHENTICATION, "MeisterTask credentials are unavailable"
            )
        if exchange.error == "request":
            return self._retry(FailureKind.TRANSPORT, "MeisterTask request failed")
        if exchange.status == 429:
            return self._retry(
                FailureKind.RATE_LIMIT, "MeisterTask rate limited the request", exchange.retry_after
            )
        if exchange.status == 408 or exchange.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "MeisterTask is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404 and self._branch == "found":
            return self._terminal(
                "notFound", FailureKind.NOT_FOUND, "MeisterTask did not expose the resource"
            )
        if exchange.status != 200:
            return self._terminal(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "MeisterTask rejected the request"
            )
        if exchange.error == "too_large":
            return self._terminal(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "MeisterTask response exceeded the configured limit",
            )
        if exchange.error:
            return self._retry(FailureKind.TRANSPORT, "MeisterTask response was interrupted")
        try:
            result = decode(json.loads(exchange.body))
        except (ValueError, TypeError):
            return self._terminal(
                "invalidResponse", FailureKind.PROTOCOL, "MeisterTask returned invalid metadata"
            )
        return QueryAttempt.branch_result(self._branch, result, Receipt())

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[_Output]:
        return QueryAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "meistertask", self._definition.operation.operation_id, message)


def _page_path(path: str, page: int, items: int, status: str = "", statuses: tuple[str, ...] = ()) -> str:
    if (
        not path
        or type(page) is not int
        or not 0 <= page <= 2**63 - 1
        or type(items) is not int
        or not 0 <= items <= 100
        or (status != "" and status not in statuses)
    ):
        return ""
    fields: dict[str, int | str] = {"page": page or 1}
    if items:
        fields["items"] = items
    if status:
        fields["status"] = status
    return f"{path}?{urlencode(sorted(fields.items()))}"


def _decode_list(
    value: object, decode: Callable[[object], _Item], *, accepts_null: bool = False
) -> tuple[_Item, ...]:
    if value is None and accepts_null:
        return ()
    if not isinstance(value, list):
        raise ValueError("MeisterTask returned a non-array list")
    return tuple(decode(item) for item in value)


def _metadata(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("MeisterTask returned a non-object resource")
    return value


def _id(raw: dict[str, object], key: str, *, requested: str = "", is_task_list: bool = False) -> str:
    value = raw.get(key)
    if type(value) is not int or value < 1 or value > (2**63 - 1 if is_task_list else 2147483647):
        raise ValueError("MeisterTask returned an invalid ID")
    identity = str(value)
    if requested and requested != identity:
        raise ValueError("MeisterTask returned a different resource")
    return identity


def _name(raw: dict[str, object]) -> str:
    name = raw.get("name")
    if not isinstance(name, str) or not name:
        raise ValueError("MeisterTask returned an invalid name")
    return name


def _status(raw: dict[str, object], accepted: tuple[int, ...] = ()) -> str:
    status = raw.get("status")
    if type(status) is not int or not 0 <= status <= 2**63 - 1 or (accepted and status not in accepted):
        raise ValueError("MeisterTask returned an invalid status")
    return str(status)


def _decode__checklist_item_summary(
    value: object, requested: str = "", parent: str = ""
) -> models.ChecklistItemSummary:
    raw = _metadata(value)
    return models.ChecklistItemSummary(
        id=_id(raw, "id", requested=requested),
        checklist_id=_id(raw, "checklist_id", requested=parent),
        name=_name(raw),
        status=_status(raw, (1, 5)),
    )


def _decode__checklist_summary(
    value: object, requested: str = "", parent: str = ""
) -> models.ChecklistSummary:
    raw = _metadata(value)
    return models.ChecklistSummary(
        id=_id(raw, "id", requested=requested),
        task_id=_id(raw, "task_id", requested=parent),
        name=_name(raw),
    )


def _decode__project_label_summary(
    value: object, requested: str = "", parent: str = ""
) -> models.ProjectLabelSummary:
    raw = _metadata(value)
    return models.ProjectLabelSummary(
        id=_id(raw, "id", requested=requested),
        project_id=_id(raw, "project_id", requested=parent),
        name=_name(raw),
    )


def _decode__task_label_summary(
    value: object, requested: str = "", parent: str = ""
) -> models.TaskLabelSummary:
    raw = _metadata(value)
    return models.TaskLabelSummary(
        id=_id(raw, "id", requested=requested),
        task_id=_id(raw, "task_id", requested=parent),
        label_id=_id(raw, "label_id"),
    )


def _decode__comment_summary(value: object, requested: str = "", parent: str = "") -> models.CommentSummary:
    raw = _metadata(value)
    return models.CommentSummary(
        id=_id(raw, "id", requested=requested),
        task_id=_id(raw, "task_id", requested=parent),
        person_id=_id(raw, "person_id"),
    )


def _decode__section_summary(value: object, requested: str = "", parent: str = "") -> models.SectionSummary:
    raw = _metadata(value)
    return models.SectionSummary(
        id=_id(raw, "id", requested=requested),
        name=_name(raw),
        status=_status(raw, (1, 2)),
        project_id=_id(raw, "project_id", requested=parent),
    )


def _decode__project_summary(value: object, requested: str = "", parent: str = "") -> models.ProjectSummary:
    raw = _metadata(value)
    return models.ProjectSummary(
        id=_id(raw, "id", requested=requested),
        name=_name(raw),
        status=_status(raw, (1, 4, 5)),
    )


def _decode__task_summary(value: object, requested: str = "", parent: str = "") -> models.TaskSummary:
    raw = _metadata(value)
    return models.TaskSummary(
        id=_id(raw, "id", requested=requested, is_task_list=True),
        name=_name(raw),
        status=_status(raw),
    )


class ListChecklistItemsOperation(_ResourceQuery[models.ListChecklistItemsInput, models.ChecklistItemsPage]):
    """Lis MeisterTask t checklist items."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(
            client, definitions.LIST_CHECKLIST_ITEMS_DEFINITION, models.ChecklistItemsPage, "listed"
        )

    async def invoke(
        self, call: Call, input: models.ListChecklistItemsInput
    ) -> QueryAttempt[models.ChecklistItemsPage]:
        """Validate input and read bounded provider metadata."""
        identity = input.checklist_id
        path = f"/checklists/{identity}/checklist_items" if _valid_task_id(identity) else ""
        path = _page_path(path, input.page, input.items)
        return await self._read(
            call,
            path,
            lambda value: models.ChecklistItemsPage(
                items=_decode_list(
                    value, lambda entry: _decode__checklist_item_summary(entry, parent=identity)
                ),
                page=input.page or 1,
            ),
        )


class GetChecklistItemOperation(_ResourceQuery[models.GetChecklistItemInput, models.ChecklistItemSummary]):
    """Get MeisterTask checklist item."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(
            client, definitions.GET_CHECKLIST_ITEM_DEFINITION, models.ChecklistItemSummary, "found"
        )

    async def invoke(
        self, call: Call, input: models.GetChecklistItemInput
    ) -> QueryAttempt[models.ChecklistItemSummary]:
        """Validate input and read bounded provider metadata."""
        identity = input.checklist_item_id
        path = f"/checklist_items/{identity}" if _valid_task_id(identity) else ""
        return await self._read(
            call, path, lambda value: _decode__checklist_item_summary(value, requested=identity)
        )


class ListTaskChecklistsOperation(_ResourceQuery[models.ListTaskChecklistsInput, models.TaskChecklistsPage]):
    """Lis MeisterTask t task checklists."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(
            client, definitions.LIST_TASK_CHECKLISTS_DEFINITION, models.TaskChecklistsPage, "listed"
        )

    async def invoke(
        self, call: Call, input: models.ListTaskChecklistsInput
    ) -> QueryAttempt[models.TaskChecklistsPage]:
        """Validate input and read bounded provider metadata."""
        identity = input.task_id
        path = f"/tasks/{identity}/checklists" if _valid_task_id(identity) else ""
        path = _page_path(path, input.page, input.items)
        return await self._read(
            call,
            path,
            lambda value: models.TaskChecklistsPage(
                checklists=_decode_list(
                    value, lambda entry: _decode__checklist_summary(entry, parent=identity)
                ),
                page=input.page or 1,
            ),
        )


class GetChecklistOperation(_ResourceQuery[models.GetChecklistInput, models.ChecklistSummary]):
    """Get MeisterTask checklist."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(client, definitions.GET_CHECKLIST_DEFINITION, models.ChecklistSummary, "found")

    async def invoke(
        self, call: Call, input: models.GetChecklistInput
    ) -> QueryAttempt[models.ChecklistSummary]:
        """Validate input and read bounded provider metadata."""
        identity = input.checklist_id
        path = f"/checklists/{identity}" if _valid_task_id(identity) else ""
        return await self._read(
            call, path, lambda value: _decode__checklist_summary(value, requested=identity)
        )


class ListProjectLabelsOperation(_ResourceQuery[models.ListProjectLabelsInput, models.ProjectLabels]):
    """Lis MeisterTask t project labels."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(client, definitions.LIST_PROJECT_LABELS_DEFINITION, models.ProjectLabels, "listed")

    async def invoke(
        self, call: Call, input: models.ListProjectLabelsInput
    ) -> QueryAttempt[models.ProjectLabels]:
        """Validate input and read bounded provider metadata."""
        identity = input.project_id
        path = f"/projects/{identity}/labels" if _valid_task_id(identity) else ""
        return await self._read(
            call,
            path,
            lambda value: models.ProjectLabels(
                labels=_decode_list(
                    value, lambda entry: _decode__project_label_summary(entry, parent=identity)
                ),
                project_id=identity,
            ),
        )


class ListTaskLabelsOperation(_ResourceQuery[models.ListTaskLabelsInput, models.TaskLabels]):
    """Lis MeisterTask t task labels."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(client, definitions.LIST_TASK_LABELS_DEFINITION, models.TaskLabels, "listed")

    async def invoke(self, call: Call, input: models.ListTaskLabelsInput) -> QueryAttempt[models.TaskLabels]:
        """Validate input and read bounded provider metadata."""
        identity = input.task_id
        path = f"/tasks/{identity}/task_labels" if _valid_task_id(identity) else ""
        return await self._read(
            call,
            path,
            lambda value: models.TaskLabels(
                labels=_decode_list(value, lambda entry: _decode__task_label_summary(entry, parent=identity)),
                task_id=identity,
            ),
        )


class ListCommentsOperation(_ResourceQuery[models.ListCommentsInput, models.CommentsPage]):
    """Lis MeisterTask t comments."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(client, definitions.LIST_COMMENTS_DEFINITION, models.CommentsPage, "listed")

    async def invoke(self, call: Call, input: models.ListCommentsInput) -> QueryAttempt[models.CommentsPage]:
        """Validate input and read bounded provider metadata."""
        identity = input.task_id
        path = f"/tasks/{identity}/comments" if _valid_task_id(identity) else ""
        path = _page_path(path, input.page, input.items)
        return await self._read(
            call,
            path,
            lambda value: models.CommentsPage(
                comments=_decode_list(value, lambda entry: _decode__comment_summary(entry, parent=identity)),
                page=input.page or 1,
            ),
        )


class GetCommentOperation(_ResourceQuery[models.GetCommentInput, models.CommentSummary]):
    """Get MeisterTask comment."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(client, definitions.GET_COMMENT_DEFINITION, models.CommentSummary, "found")

    async def invoke(self, call: Call, input: models.GetCommentInput) -> QueryAttempt[models.CommentSummary]:
        """Validate input and read bounded provider metadata."""
        identity = input.comment_id
        path = f"/comments/{identity}" if _valid_task_id(identity) else ""
        return await self._read(call, path, lambda value: _decode__comment_summary(value, requested=identity))


class ListSectionsOperation(_ResourceQuery[models.ListSectionsInput, models.SectionsPage]):
    """Lis MeisterTask t sections."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(client, definitions.LIST_SECTIONS_DEFINITION, models.SectionsPage, "listed")

    async def invoke(self, call: Call, input: models.ListSectionsInput) -> QueryAttempt[models.SectionsPage]:
        """Validate input and read bounded provider metadata."""
        path = "/sections"
        path = _page_path(path, input.page, input.items, input.status, ("active", "trashed", "all"))
        return await self._read(
            call,
            path,
            lambda value: models.SectionsPage(
                sections=_decode_list(value, _decode__section_summary),
                page=input.page or 1,
            ),
        )


class GetSectionOperation(_ResourceQuery[models.GetSectionInput, models.SectionSummary]):
    """Get MeisterTask section."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(client, definitions.GET_SECTION_DEFINITION, models.SectionSummary, "found")

    async def invoke(self, call: Call, input: models.GetSectionInput) -> QueryAttempt[models.SectionSummary]:
        """Validate input and read bounded provider metadata."""
        identity = input.section_id
        path = f"/sections/{identity}" if _valid_task_id(identity) else ""
        return await self._read(call, path, lambda value: _decode__section_summary(value, requested=identity))


class ListProjectsOperation(_ResourceQuery[models.ListProjectsInput, models.ProjectsPage]):
    """Lis MeisterTask t projects."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(client, definitions.LIST_PROJECTS_DEFINITION, models.ProjectsPage, "listed")

    async def invoke(self, call: Call, input: models.ListProjectsInput) -> QueryAttempt[models.ProjectsPage]:
        """Validate input and read bounded provider metadata."""
        path = "/projects"
        path = _page_path(path, input.page, input.items, input.status, ("active", "archived", "all"))
        return await self._read(
            call,
            path,
            lambda value: models.ProjectsPage(
                projects=_decode_list(value, _decode__project_summary),
                page=input.page or 1,
            ),
        )


class GetProjectOperation(_ResourceQuery[models.GetProjectInput, models.ProjectSummary]):
    """Get MeisterTask project."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(client, definitions.GET_PROJECT_DEFINITION, models.ProjectSummary, "found")

    async def invoke(self, call: Call, input: models.GetProjectInput) -> QueryAttempt[models.ProjectSummary]:
        """Validate input and read bounded provider metadata."""
        identity = input.project_id
        path = f"/projects/{identity}" if _valid_task_id(identity) else ""
        return await self._read(call, path, lambda value: _decode__project_summary(value, requested=identity))


class ListTasksOperation(_ResourceQuery[models.ListTasksInput, models.TasksPage]):
    """Lis MeisterTask t tasks."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client for this Query."""
        super().__init__(client, definitions.LIST_TASKS_DEFINITION, models.TasksPage, "listed")

    async def invoke(self, call: Call, input: models.ListTasksInput) -> QueryAttempt[models.TasksPage]:
        """Validate input and read bounded provider metadata."""
        path = "/tasks"
        path = _page_path(
            path,
            input.page,
            input.items,
            input.status,
            ("open", "completed", "completed_archived", "trashed"),
        )
        return await self._read(
            call,
            path,
            lambda value: models.TasksPage(
                tasks=_decode_list(value, _decode__task_summary, accepts_null=True),
                page=input.page or 1,
            ),
        )
