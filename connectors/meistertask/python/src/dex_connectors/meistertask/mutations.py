# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Repeat-safe MeisterTask mutations."""

from __future__ import annotations

import json
import re
from calendar import monthrange
from collections.abc import Callable
from typing import TYPE_CHECKING, Generic, TypeVar

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    Receipt,
)

from . import models
from ._generated import definitions
from .client import _valid_task_id
from .queries import (
    _decode_checklist_item_summary,
    _decode_checklist_summary,
    _decode_project_summary,
    _decode_section_summary,
    _decode_task_summary,
)

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
Payload = dict[str, str | int]
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_DUE = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))"
)


class _SafeMutation(Generic[_Input, _Output]):
    def __init__(
        self, client: Client, definition: MutationDefinition, empty: Callable[[], _Output], branch: str
    ) -> None:
        self._client = client
        self._definition = definition
        self._empty = empty
        self._branch = branch

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation definition."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Preserve the stable Dex call identity across retries."""
        return IdempotencyKey(call_id)

    async def _write(
        self, call: Call, path: str, decode: Callable[[bytes], _Output], payload: Payload | None = None
    ) -> MutationAttempt[_Output]:
        method = "DELETE" if payload is None else "PUT"
        response = await self._client._request(call, method, path, payload)
        if response.error == "credential":
            return self._terminal(
                "defect", FailureKind.AUTHENTICATION, "MeisterTask credentials are unavailable"
            )
        if response.error == "request":
            return self._retry(FailureKind.TRANSPORT, "MeisterTask request failed")
        if response.status == 429:
            return self._retry(
                FailureKind.RATE_LIMIT, "MeisterTask rate limited the request", response.retry_after
            )
        if response.status == 408 or response.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "MeisterTask is temporarily unavailable", response.retry_after
            )
        if response.status != 200 and not (method == "DELETE" and response.status == 204):
            if _definite_refusal(response.status, response.body):
                if response.status == 404:
                    return self._terminal(
                        "notFound", FailureKind.NOT_FOUND, "MeisterTask did not expose the resource"
                    )
                return self._terminal(
                    "providerRejected", FailureKind.PROVIDER_REJECTION, "MeisterTask rejected the request"
                )
            return self._retry(
                FailureKind.TRANSPORT, "MeisterTask write outcome is unknown", response.retry_after
            )
        if response.error:
            if method == "PUT" and response.error == "too_large":
                return self._retry(
                    FailureKind.RESPONSE_TOO_LARGE, "MeisterTask response exceeded the configured limit"
                )
            return self._retry(FailureKind.TRANSPORT, "MeisterTask response was interrupted")
        try:
            value = decode(response.body)
        except (TypeError, ValueError):
            return self._retry(FailureKind.PROTOCOL, "MeisterTask write response did not confirm the result")
        return MutationAttempt.branch_result(self._branch, value, Receipt())

    def _defect(self) -> MutationAttempt[_Output]:
        return self._terminal("defect", FailureKind.VALIDATION, "MeisterTask mutation input is invalid")

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "meistertask", self._definition.operation.operation_id, message)


def _definite_refusal(status: int, body: bytes) -> bool:
    if status not in _REFUSAL_STATUSES:
        return False
    try:
        envelope = json.loads(body)
    except ValueError:
        return False
    if not isinstance(envelope, dict):
        return False
    if any(envelope.get(key) is True for key in ("success", "accepted")):
        return False
    if any(envelope.get(key) not in (None, {}) for key in ("id", "content", "data")):
        return False
    return any(envelope.get(key) not in (None, "", [], {}) for key in ("error", "errors", "message"))


def _valid_due(value: str) -> bool:
    match = _DUE.fullmatch(value)
    if match is None:
        return False
    year, month, day, hour, minute, second, zone_hour, zone_minute = (
        int(part or 0) for part in match.groups()
    )
    return (
        1 <= month <= 12
        and 1 <= day <= monthrange(year, month)[1]
        and hour < 24
        and minute < 60
        and second < 60
        and zone_hour <= 24
        and zone_minute <= 60
    )


class UpdateChecklistItemOperation(
    _SafeMutation[models.UpdateChecklistItemInput, models.ChecklistItemSummary]
):
    """Update a MeisterTask checklistitem."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.UPDATE_CHECKLIST_ITEM_DEFINITION, models.ChecklistItemSummary, "updated"
        )

    async def invoke(
        self, call: Call, input: models.UpdateChecklistItemInput
    ) -> MutationAttempt[models.ChecklistItemSummary]:
        """Validate input and send an idempotent write."""
        identity = input.checklist_item_id
        if not _valid_task_id(identity):
            return self._defect()
        payload: Payload = {}
        if input.name is not None:
            if not isinstance(input.name, str) or not input.name.strip():
                return self._defect()
            payload["name"] = input.name
        if input.status is not None:
            if type(input.status) is not int or input.status not in (1, 5):
                return self._defect()
            payload["status"] = input.status
        if not payload:
            return self._defect()
        return await self._write(
            call,
            f"/checklist_items/{identity}",
            lambda body: _decode_checklist_item_summary(json.loads(body), identity),
            payload,
        )


class DeleteChecklistItemOperation(
    _SafeMutation[models.DeleteChecklistItemInput, models.DeletedChecklistItem]
):
    """Remove a MeisterTask checklistitem."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.DELETE_CHECKLIST_ITEM_DEFINITION, models.DeletedChecklistItem, "deleted"
        )

    async def invoke(
        self, call: Call, input: models.DeleteChecklistItemInput
    ) -> MutationAttempt[models.DeletedChecklistItem]:
        """Validate input and send an idempotent write."""
        identity = input.checklist_item_id
        if not _valid_task_id(identity):
            return self._defect()
        return await self._write(
            call, f"/checklist_items/{identity}", lambda _: models.DeletedChecklistItem(identity)
        )


class UpdateChecklistOperation(_SafeMutation[models.UpdateChecklistInput, models.ChecklistSummary]):
    """Update a MeisterTask checklist."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_CHECKLIST_DEFINITION, models.ChecklistSummary, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateChecklistInput
    ) -> MutationAttempt[models.ChecklistSummary]:
        """Validate input and send an idempotent write."""
        identity = input.checklist_id
        if not _valid_task_id(identity):
            return self._defect()
        payload: Payload = {}
        if input.name is not None:
            if not isinstance(input.name, str) or not input.name.strip():
                return self._defect()
            payload["name"] = input.name
        if not payload:
            return self._defect()
        return await self._write(
            call,
            f"/checklists/{identity}",
            lambda body: _decode_checklist_summary(json.loads(body), identity),
            payload,
        )


class DeleteChecklistOperation(_SafeMutation[models.DeleteChecklistInput, models.DeletedChecklist]):
    """Remove a MeisterTask checklist."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_CHECKLIST_DEFINITION, models.DeletedChecklist, "deleted")

    async def invoke(
        self, call: Call, input: models.DeleteChecklistInput
    ) -> MutationAttempt[models.DeletedChecklist]:
        """Validate input and send an idempotent write."""
        identity = input.checklist_id
        if not _valid_task_id(identity):
            return self._defect()
        return await self._write(call, f"/checklists/{identity}", lambda _: models.DeletedChecklist(identity))


class RemoveTaskLabelOperation(_SafeMutation[models.RemoveTaskLabelInput, models.RemovedTaskLabel]):
    """Remove a MeisterTask tasklabel."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.REMOVE_TASK_LABEL_DEFINITION, models.RemovedTaskLabel, "removed")

    async def invoke(
        self, call: Call, input: models.RemoveTaskLabelInput
    ) -> MutationAttempt[models.RemovedTaskLabel]:
        """Validate input and send an idempotent write."""
        identity = input.task_label_id
        if not _valid_task_id(identity):
            return self._defect()
        return await self._write(
            call, f"/task_labels/{identity}", lambda _: models.RemovedTaskLabel(identity)
        )


class DeleteCommentOperation(_SafeMutation[models.DeleteCommentInput, models.DeletedComment]):
    """Remove a MeisterTask comment."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_COMMENT_DEFINITION, models.DeletedComment, "deleted")

    async def invoke(
        self, call: Call, input: models.DeleteCommentInput
    ) -> MutationAttempt[models.DeletedComment]:
        """Validate input and send an idempotent write."""
        identity = input.comment_id
        if not _valid_task_id(identity):
            return self._defect()
        return await self._write(call, f"/comments/{identity}", lambda _: models.DeletedComment(identity))


class UpdateSectionOperation(_SafeMutation[models.UpdateSectionInput, models.SectionSummary]):
    """Update a MeisterTask section."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_SECTION_DEFINITION, models.SectionSummary, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateSectionInput
    ) -> MutationAttempt[models.SectionSummary]:
        """Validate input and send an idempotent write."""
        identity = input.section_id
        if not _valid_task_id(identity):
            return self._defect()
        payload: Payload = {}
        if input.name is not None:
            if not isinstance(input.name, str) or not input.name.strip():
                return self._defect()
            payload["name"] = input.name
        if input.status is not None:
            if type(input.status) is not int or input.status not in (1, 2):
                return self._defect()
            payload["status"] = input.status
        if not payload:
            return self._defect()
        return await self._write(
            call,
            f"/sections/{identity}",
            lambda body: _decode_section_summary(json.loads(body), identity),
            payload,
        )


class UpdateProjectOperation(_SafeMutation[models.UpdateProjectInput, models.ProjectSummary]):
    """Update a MeisterTask project."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_PROJECT_DEFINITION, models.ProjectSummary, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateProjectInput
    ) -> MutationAttempt[models.ProjectSummary]:
        """Validate input and send an idempotent write."""
        identity = input.project_id
        if not _valid_task_id(identity):
            return self._defect()
        payload: Payload = {}
        if input.name is not None:
            if not isinstance(input.name, str) or not input.name.strip():
                return self._defect()
            payload["name"] = input.name
        if input.notes is not None:
            if not isinstance(input.notes, str):
                return self._defect()
            payload["notes"] = input.notes
        if input.status is not None:
            if type(input.status) is not int or input.status not in (1, 4, 5):
                return self._defect()
            payload["status"] = input.status
        if not payload:
            return self._defect()
        return await self._write(
            call,
            f"/projects/{identity}",
            lambda body: _decode_project_summary(json.loads(body), identity),
            payload,
        )


class UpdateTaskOperation(_SafeMutation[models.UpdateTaskInput, models.TaskSummary]):
    """Update a MeisterTask task."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_TASK_DEFINITION, models.TaskSummary, "updated")

    async def invoke(self, call: Call, input: models.UpdateTaskInput) -> MutationAttempt[models.TaskSummary]:
        """Validate input and send an idempotent write."""
        identity = input.task_id
        if not _valid_task_id(identity):
            return self._defect()
        payload: Payload = {}
        if input.name is not None:
            if not isinstance(input.name, str) or not input.name.strip():
                return self._defect()
            payload["name"] = input.name
        if input.notes is not None:
            if not isinstance(input.notes, str):
                return self._defect()
            payload["notes"] = input.notes
        if input.status is not None:
            if type(input.status) is not int or input.status not in (1, 2, 8, 18):
                return self._defect()
            payload["status"] = input.status
        if input.assigned_to_id is not None:
            if type(input.assigned_to_id) is not int or not _valid_task_id(str(input.assigned_to_id)):
                return self._defect()
            payload["assigned_to_id"] = input.assigned_to_id
        if input.section_id is not None:
            if type(input.section_id) is not int or not _valid_task_id(str(input.section_id)):
                return self._defect()
            payload["section_id"] = input.section_id
        if input.due is not None:
            if not isinstance(input.due, str) or not _valid_due(input.due):
                return self._defect()
            payload["due"] = input.due
        if not payload:
            return self._defect()
        return await self._write(
            call, f"/tasks/{identity}", lambda body: _decode_task_summary(json.loads(body), identity), payload
        )
