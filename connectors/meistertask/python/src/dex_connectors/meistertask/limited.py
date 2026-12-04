# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""MeisterTask writes guarded by durable send counts and provider ID checkpoints."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime
from typing import TYPE_CHECKING, TypeVar
from urllib.parse import quote

from dex_connectors.sdk import Call, FailureKind, MutationAttempt, Receipt
from dex_connectors.sdk.providerhttp import is_header_safe_credential
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from . import models
from ._generated import definitions
from .client import _Exchange, _valid_task_id
from .mutations import Payload, _definite_refusal, _Input, _SafeMutation
from .queries import (
    _decode_checklist_item_summary,
    _decode_checklist_summary,
    _decode_comment_summary,
    _decode_project_summary,
    _decode_section_summary,
    _decode_task_label_summary,
    _decode_task_summary,
)

if TYPE_CHECKING:
    from .client import Client

_Metadata = TypeVar(
    "_Metadata",
    bound=models.ChecklistItemSummary
    | models.ChecklistSummary
    | models.CommentSummary
    | models.ProjectSummary
    | models.SectionSummary
    | models.TaskLabelSummary
    | models.TaskSummary,
)


class _LimitedMutation(_SafeMutation[_Input, _Metadata]):
    async def _create(
        self,
        call: Call,
        path: str,
        payload: Payload,
        readback_prefix: str,
        decode: Callable[[object, str], _Metadata],
        matches: Callable[[_Metadata], bool],
    ) -> MutationAttempt[_Metadata]:
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return self._terminal(
                "defect", FailureKind.LOCAL_DEFECT, "MeisterTask dispatch fence is unavailable"
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.AVAILABILITY, "MeisterTask dispatch checkpoint is unavailable")
        provider_id = decision.marker.provider_id if decision.marker else ""
        at_cap = decision.kind == DecisionKind.READ_BACK_REQUIRED
        if provider_id:
            return await self._read_back(call, path, readback_prefix, provider_id, at_cap, decode, matches)
        if at_cap:
            return self._uncertain(FailureKind.TRANSPORT, "An earlier MeisterTask write may have succeeded")
        prior = decision.prior_send_upper_bound
        can_resend = prior + 1 < call.max_sends
        token = await self._client._resolve_token(call)
        if token is None:
            if prior:
                return self._uncertain(FailureKind.AUTHENTICATION, "An earlier write may have succeeded")
            try:
                await fence.record_not_sent()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(
                    FailureKind.AVAILABILITY, "MeisterTask credential checkpoint is unavailable"
                )
            return self._terminal(
                "defect", FailureKind.AUTHENTICATION, "MeisterTask credentials are unavailable"
            )
        if not is_header_safe_credential(token):
            return self._terminal("defect", FailureKind.AUTHENTICATION, "MeisterTask credentials are invalid")

        async def send(_: datetime) -> _Exchange:
            return await self._client._request(call, "POST", path, payload, api_token=token)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return self._retry(FailureKind.TRANSPORT, "MeisterTask dispatch was deferred")
        except TimeoutError:
            return self._retry_or_uncertain(can_resend, FailureKind.TRANSPORT)
        if response.error == "request":
            if response.provably_not_sent:
                try:
                    await fence.record_can_resend()
                except (CheckpointError, DispatchNotAllowedError):
                    return self._retry_or_uncertain(can_resend, FailureKind.TRANSPORT)
                return self._retry(FailureKind.TRANSPORT, "MeisterTask was unreachable before sending")
            return self._retry_or_uncertain(can_resend, FailureKind.TRANSPORT)
        if response.status in (429, 503):
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "MeisterTask resend checkpoint is unavailable")
            kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
            return self._retry(kind, "MeisterTask did not process the write", response.retry_after)
        if response.status == 408 or response.status >= 500:
            return self._retry_or_uncertain(can_resend, FailureKind.AVAILABILITY, response.retry_after)
        if not 200 <= response.status < 300:
            if not response.error and _definite_refusal(response.status, response.body):
                if prior:
                    return self._uncertain(
                        FailureKind.TRANSPORT, "An earlier MeisterTask write may have succeeded"
                    )
                try:
                    await fence.record_can_resend()
                except (CheckpointError, DispatchNotAllowedError):
                    return self._retry(FailureKind.TRANSPORT, "MeisterTask refusal checkpoint is unavailable")
                return self._terminal(
                    "providerRejected", FailureKind.PROVIDER_REJECTION, "MeisterTask rejected the request"
                )
            return self._retry_or_uncertain(can_resend, FailureKind.TRANSPORT, response.retry_after)
        if response.error:
            return self._retry_or_uncertain(can_resend, FailureKind.TRANSPORT)
        try:
            value = decode(json.loads(response.body), "")
            if not matches(value):
                raise ValueError("MeisterTask returned different resource metadata")
        except (ValueError, TypeError):
            return self._retry_or_uncertain(can_resend, FailureKind.PROTOCOL)
        try:
            await fence.record_provider_id(value.id)
        except (CheckpointError, DispatchNotAllowedError, ValueError):
            return self._uncertain(
                FailureKind.LOCAL_DEFECT, "MeisterTask provider ID could not be checkpointed"
            )
        return MutationAttempt.branch_result(self._branch, value, Receipt())

    async def _read_back(
        self,
        call: Call,
        path: str,
        prefix: str,
        provider_id: str,
        at_cap: bool,
        decode: Callable[[object, str], _Metadata],
        matches: Callable[[_Metadata], bool],
    ) -> MutationAttempt[_Metadata]:
        response = await self._client._get_path(
            call, prefix + quote(provider_id, safe="") if prefix else path
        )
        if response.status == 200 and not response.error:
            try:
                response_value = json.loads(response.body)
                if prefix:
                    value = decode(response_value, provider_id)
                else:
                    value = _find_attachment(response_value, provider_id, decode, matches)
                return MutationAttempt.branch_result(
                    self._branch, value, Receipt(provider_object_id=provider_id)
                )
            except (ValueError, TypeError):
                pass  # The provider response did not confirm the checkpointed ID.
        if at_cap:
            return self._uncertain(
                FailureKind.TRANSPORT,
                "MeisterTask read-back did not confirm the write",
                Receipt(provider_object_id=provider_id) if prefix else Receipt(),
            )
        kind = FailureKind.TRANSPORT if prefix else FailureKind.AVAILABILITY
        return self._retry(kind, "MeisterTask read-back is unavailable", response.retry_after)

    def _retry_or_uncertain(
        self, can_resend: bool, kind: FailureKind, delay: float = 0
    ) -> MutationAttempt[_Metadata]:
        message = "MeisterTask write outcome is unknown"
        if can_resend:
            return self._retry(kind, message, delay)
        return self._uncertain(kind, message)

    def _uncertain(
        self, kind: FailureKind, message: str, receipt: Receipt | None = None
    ) -> MutationAttempt[_Metadata]:
        return MutationAttempt.uncertain(
            self._empty(), self._failure(kind, message), receipt if receipt is not None else Receipt()
        )


def _find_attachment(
    raw: object,
    identity: str,
    decode: Callable[[object, str], _Metadata],
    matches: Callable[[_Metadata], bool],
) -> _Metadata:
    if isinstance(raw, list):
        for entry in raw:
            try:
                value = decode(entry, identity)
            except (ValueError, TypeError):
                continue
            if matches(value):
                return value
    raise ValueError("MeisterTask did not return the expected attachment")


def _valid_text(value: str, size: int) -> bool:
    return isinstance(value, str) and bool(value.strip()) and len(value.encode()) <= size


class CreateChecklistItemOperation(
    _LimitedMutation[models.CreateChecklistItemInput, models.ChecklistItemSummary]
):
    """Create a MeisterTask checklistitem."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.CREATE_CHECKLIST_ITEM_DEFINITION, models.ChecklistItemSummary, "created"
        )

    async def invoke(
        self, call: Call, input: models.CreateChecklistItemInput
    ) -> MutationAttempt[models.ChecklistItemSummary]:
        """Validate input and dispatch the bounded write."""
        identity = input.checklist_id
        if not _valid_task_id(identity):
            return self._defect()
        if not _valid_text(input.name, 255):
            return self._defect()
        payload: Payload = {"name": input.name}
        return await self._create(
            call,
            f"/checklists/{identity}/checklist_items",
            payload,
            "/checklist_items/",
            _decode_checklist_item_summary,
            lambda value: value.name == input.name and value.checklist_id == identity,
        )


class CreateTaskChecklistOperation(
    _LimitedMutation[models.CreateTaskChecklistInput, models.ChecklistSummary]
):
    """Create a MeisterTask checklist."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.CREATE_TASK_CHECKLIST_DEFINITION, models.ChecklistSummary, "created"
        )

    async def invoke(
        self, call: Call, input: models.CreateTaskChecklistInput
    ) -> MutationAttempt[models.ChecklistSummary]:
        """Validate input and dispatch the bounded write."""
        identity = input.task_id
        if not _valid_task_id(identity):
            return self._defect()
        if not _valid_text(input.name, 255):
            return self._defect()
        payload: Payload = {"name": input.name}
        return await self._create(
            call,
            f"/tasks/{identity}/checklists",
            payload,
            "/checklists/",
            _decode_checklist_summary,
            lambda value: value.name == input.name and value.task_id == identity,
        )


class AddTaskLabelOperation(_LimitedMutation[models.AddTaskLabelInput, models.TaskLabelSummary]):
    """Attach a label to a MeisterTask task."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.ADD_TASK_LABEL_DEFINITION, models.TaskLabelSummary, "added")

    async def invoke(
        self, call: Call, input: models.AddTaskLabelInput
    ) -> MutationAttempt[models.TaskLabelSummary]:
        """Validate input and dispatch the bounded write."""
        identity = input.task_id
        if not _valid_task_id(identity):
            return self._defect()
        if not _valid_task_id(input.label_id):
            return self._defect()
        payload: Payload = {"label_id": int(input.label_id)}
        return await self._create(
            call,
            f"/tasks/{identity}/task_labels",
            payload,
            "",
            _decode_task_label_summary,
            lambda value: value.task_id == identity and value.label_id == input.label_id,
        )


class CreateCommentOperation(_LimitedMutation[models.CreateCommentInput, models.CommentSummary]):
    """Create a MeisterTask comment."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_COMMENT_DEFINITION, models.CommentSummary, "created")

    async def invoke(
        self, call: Call, input: models.CreateCommentInput
    ) -> MutationAttempt[models.CommentSummary]:
        """Validate input and dispatch the bounded write."""
        identity = input.task_id
        if not _valid_task_id(identity):
            return self._defect()
        if not _valid_text(input.text, 65536):
            return self._defect()
        payload: Payload = {"text": input.text}
        return await self._create(
            call,
            f"/tasks/{identity}/comments",
            payload,
            "/comments/",
            _decode_comment_summary,
            lambda value: value.task_id == identity,
        )


class CreateSectionOperation(_LimitedMutation[models.CreateSectionInput, models.SectionSummary]):
    """Create a MeisterTask section."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_SECTION_DEFINITION, models.SectionSummary, "created")

    async def invoke(
        self, call: Call, input: models.CreateSectionInput
    ) -> MutationAttempt[models.SectionSummary]:
        """Validate input and dispatch the bounded write."""
        identity = input.project_id
        if not _valid_task_id(identity):
            return self._defect()
        if not _valid_text(input.name, 255):
            return self._defect()
        payload: Payload = {"name": input.name}
        return await self._create(
            call,
            f"/projects/{identity}/sections",
            payload,
            "/sections/",
            _decode_section_summary,
            lambda value: value.name == input.name and value.project_id == identity,
        )


class CreateProjectOperation(_LimitedMutation[models.CreateProjectInput, models.ProjectSummary]):
    """Create a MeisterTask project."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_PROJECT_DEFINITION, models.ProjectSummary, "created")

    async def invoke(
        self, call: Call, input: models.CreateProjectInput
    ) -> MutationAttempt[models.ProjectSummary]:
        """Validate input and dispatch the bounded write."""
        if not _valid_text(input.name, 255):
            return self._defect()
        payload: Payload = {"name": input.name}
        if not isinstance(input.notes, str) or len(input.notes.encode()) > 65536:
            return self._defect()
        if input.notes:
            payload["notes"] = input.notes
        return await self._create(
            call,
            "/projects",
            payload,
            "/projects/",
            _decode_project_summary,
            lambda value: value.name == input.name,
        )


class CreateTaskOperation(_LimitedMutation[models.CreateTaskInput, models.TaskSummary]):
    """Create a MeisterTask task."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_TASK_DEFINITION, models.TaskSummary, "created")

    async def invoke(self, call: Call, input: models.CreateTaskInput) -> MutationAttempt[models.TaskSummary]:
        """Validate input and dispatch the bounded write."""
        identity = input.section_id
        if not _valid_task_id(identity):
            return self._defect()
        if not _valid_text(input.name, 255):
            return self._defect()
        payload: Payload = {"name": input.name}
        if not isinstance(input.notes, str) or len(input.notes.encode()) > 65536:
            return self._defect()
        if input.notes:
            payload["notes"] = input.notes
        return await self._create(
            call,
            f"/sections/{identity}/tasks",
            payload,
            "/tasks/",
            _decode_task_summary,
            lambda value: value.name == input.name,
        )
