# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Lever absolute replacements, activation changes, and deletes."""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Sequence
from typing import Any, ClassVar, Generic, TypeVar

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
from .client import Client, _decode_opportunity, _Exchange, _valid_opportunity_id
from .queries import (
    _id,
    _interview,
    _object,
    _posting,
    _user,
    _valid_email,
    _valid_posting_state,
    _with_query,
)

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


class _MutationOperation(Generic[_Input, _Output]):
    _definition: ClassVar[MutationDefinition]
    _output: Callable[[], _Output]

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated mutation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Correlate Dex attempts without sending a deduplication header to Lever."""
        return IdempotencyKey(call_id)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "lever", self._definition.operation.operation_id, message)

    def _branch(
        self, branch: str, kind: FailureKind, message: str, receipt: Receipt
    ) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self._output(), receipt, self._failure(kind, message))

    def _invalid(self, message: str) -> MutationAttempt[_Output]:
        return self._branch("defect", FailureKind.VALIDATION, message, Receipt())

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _exchange_failure(
        self,
        response: _Exchange,
        receipt: Receipt,
        action: str,
        *,
        prioritize_status: bool = False,
    ) -> MutationAttempt[_Output] | None:
        if response.error == "credential":
            return self._branch(
                "defect", FailureKind.AUTHENTICATION, "Lever credentials are unavailable", receipt
            )
        if response.error == "request" or (response.error and not prioritize_status):
            return self._retry(FailureKind.TRANSPORT, f"Lever {action} outcome is unknown")
        if response.status == 429:
            return self._retry(FailureKind.RATE_LIMIT, f"Lever rate limited {action}", response.retry_after)
        if response.status == 408 or response.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, f"Lever {action} outcome is unknown", response.retry_after
            )
        return None

    def _not_found(self, resource: str, receipt: Receipt) -> MutationAttempt[_Output]:
        return self._branch("notFound", FailureKind.NOT_FOUND, f"Lever did not find the {resource}", receipt)

    def _rejected(self, action: str, receipt: Receipt) -> MutationAttempt[_Output]:
        return self._branch(
            "providerRejected", FailureKind.PROVIDER_REJECTION, f"Lever rejected {action}", receipt
        )

    def _confirmed(
        self,
        response: _Exchange,
        decoder: Callable[[Any], _Output],
        matches: Callable[[_Output], bool],
        action: str,
        receipt: Receipt,
        branch: str = "updated",
    ) -> MutationAttempt[_Output]:
        try:
            result = decoder(_data(response.body))
            if matches(result):
                return MutationAttempt.branch_result(branch, result, receipt)
        except (ValueError, TypeError, RecursionError):
            pass
        return self._retry(FailureKind.PROTOCOL, f"Lever did not confirm {action}")


class _OpportunityStateWrite(_MutationOperation[_Input, _Output]):
    async def _replace(
        self,
        call: Call,
        opportunity_id: str,
        action: str,
        suffix: str,
        payload: dict[str, Any],
        decode: Callable[[bytes, str], _Output],
        matches: Callable[[_Output], bool],
    ) -> MutationAttempt[_Output]:
        receipt = _receipt(call, opportunity_id)
        path = f"/opportunities/{opportunity_id}"
        current = await self._client._request(call, "GET", path)
        failure = self._read_failure(current, receipt, action, after_write=False)
        if failure is not None:
            return failure
        try:
            initial_state = decode(current.body, opportunity_id)
        except (ValueError, TypeError, RecursionError):
            return self._branch(
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Lever returned invalid opportunity JSON",
                receipt,
            )
        if matches(initial_state):
            return MutationAttempt.branch_result("updated", initial_state, receipt)
        write = await self._client._request(call, "PUT", path + suffix, payload)
        failure = self._exchange_failure(write, receipt, action, prioritize_status=True)
        if failure is not None:
            return failure
        if write.status == 404:
            return self._not_found("opportunity", receipt)
        if not 200 <= write.status < 300:
            return self._rejected(f"HTTP {write.status}", receipt)
        if write.error == "too_large":
            return self._retry(
                FailureKind.RESPONSE_TOO_LARGE, "Lever write response exceeded the configured limit"
            )
        if write.error:
            return self._retry(FailureKind.TRANSPORT, "Lever write response was interrupted")
        updated = await self._client._request(call, "GET", path)
        failure = self._read_failure(updated, receipt, action, after_write=True)
        if failure is not None:
            return failure
        try:
            state = decode(updated.body, opportunity_id)
        except (ValueError, TypeError, RecursionError):
            return self._retry(FailureKind.PROTOCOL, f"Lever {action} read-back was invalid")
        if not matches(state):
            return self._retry(
                FailureKind.AVAILABILITY, f"Lever has not shown the requested {action} state yet"
            )
        return MutationAttempt.branch_result("updated", state, receipt)

    def _read_failure(
        self,
        response: _Exchange,
        receipt: Receipt,
        action: str,
        *,
        after_write: bool,
    ) -> MutationAttempt[_Output] | None:
        failure = self._exchange_failure(response, receipt, f"{action} read", prioritize_status=True)
        if failure is not None:
            return failure
        if response.status != 200:
            if after_write:
                delay = 0 if response.status == 404 else response.retry_after
                return self._retry(FailureKind.AVAILABILITY, f"Lever {action} read-back failed", delay)
            if response.status == 404:
                return self._not_found("opportunity", receipt)
            return self._rejected(f"HTTP {response.status}", receipt)
        if response.error == "too_large":
            message = "Lever response exceeded the configured limit"
            if after_write:
                return self._retry(FailureKind.RESPONSE_TOO_LARGE, message)
            return self._branch("invalidResponse", FailureKind.RESPONSE_TOO_LARGE, message, receipt)
        if response.error:
            return self._retry(FailureKind.TRANSPORT, "Lever response was interrupted")
        return None


class UpdateOpportunityStageOperation(
    _OpportunityStateWrite[models.UpdateOpportunityStageInput, models.OpportunityStage]
):
    """Set the absolute stage and verify it with a provider read-back."""

    _definition = definitions.UPDATE_OPPORTUNITY_STAGE_DEFINITION
    _output = models.OpportunityStage

    async def invoke(
        self,
        call: Call,
        input: models.UpdateOpportunityStageInput,
    ) -> MutationAttempt[models.OpportunityStage]:
        """Set the stage when the provider has not already applied it."""
        if not _valid_opportunity_id(input.opportunity_id) or not _valid_opportunity_id(input.stage_id):
            return self._invalid("opportunity and stage IDs must be UUIDs")
        return await self._replace(
            call,
            input.opportunity_id,
            "stage",
            "/stage",
            {"stage": input.stage_id},
            _decode_opportunity,
            lambda state: state.stage == input.stage_id,
        )


class SetOpportunityArchiveStateOperation(
    _OpportunityStateWrite[models.SetOpportunityArchiveStateInput, models.OpportunityArchiveState],
):
    """Set the archive reason or restore an opportunity to the active pipeline."""

    _definition = definitions.SET_OPPORTUNITY_ARCHIVE_STATE_DEFINITION
    _output = models.OpportunityArchiveState

    async def invoke(
        self,
        call: Call,
        input: models.SetOpportunityArchiveStateInput,
    ) -> MutationAttempt[models.OpportunityArchiveState]:
        """Set and confirm the desired archive state."""
        if not _valid_opportunity_id(input.opportunity_id) or (
            input.reason_id != "" and not _valid_opportunity_id(input.reason_id)
        ):
            return self._invalid("opportunity and archive reason IDs must be UUIDs")
        return await self._replace(
            call,
            input.opportunity_id,
            "archive",
            "/archived",
            {"reason": input.reason_id or None},
            _archive_state,
            lambda state: state.reason_id == input.reason_id,
        )


class UpdatePostingOperation(_MutationOperation[models.UpdatePostingInput, models.Posting]):
    """Replace and verify a posting's title and state."""

    _definition = definitions.UPDATE_POSTING_DEFINITION
    _output = models.Posting

    async def invoke(self, call: Call, input: models.UpdatePostingInput) -> MutationAttempt[models.Posting]:
        """Send one absolute posting update."""
        if not (
            _valid_opportunity_id(input.id)
            and _valid_opportunity_id(input.perform_as_user_id)
            and _valid_candidate_name(input.title)
            and _valid_posting_state(input.state)
        ):
            return self._invalid("posting ID, title, state, or actor is invalid")
        receipt = _receipt(call, input.id)
        path = _with_query(f"/postings/{input.id}", {"perform_as": input.perform_as_user_id})
        response = await self._client._request(
            call, "POST", path, {"text": input.title, "state": input.state}
        )
        failure = self._exchange_failure(response, receipt, "posting update", prioritize_status=True)
        if failure is not None:
            return failure
        if response.status == 404:
            return self._not_found("posting", receipt)
        if response.status != 200:
            return self._rejected("posting update", receipt)
        if response.error == "too_large":
            return self._retry(FailureKind.RESPONSE_TOO_LARGE, "Lever posting response exceeded the limit")
        if response.error:
            return self._retry(FailureKind.TRANSPORT, "Lever posting response was interrupted")
        return self._confirmed(
            response,
            _posting,
            lambda posting: posting == models.Posting(input.id, input.title, input.state),
            "posting update",
            receipt,
        )


class _NoteWrite(_MutationOperation[_Input, models.NoteIdentity]):
    _output = models.NoteIdentity

    async def _send(
        self,
        call: Call,
        opportunity_id: str,
        note_id: str,
        payload: dict[str, Any] | None = None,
    ) -> MutationAttempt[models.NoteIdentity]:
        receipt = _receipt(call, note_id)
        is_delete = payload is None
        path = f"/opportunities/{opportunity_id}/notes/{note_id}"
        response = await self._client._request(call, "DELETE" if is_delete else "PUT", path, payload)
        failure = self._exchange_failure(response, receipt, "note write")
        if failure is not None:
            return failure
        if is_delete and response.status in (204, 404):
            return MutationAttempt.branch_result("deleted", models.NoteIdentity(note_id), receipt)
        if response.status == 404:
            return self._not_found("note", receipt)
        if response.status != 200:
            return self._rejected("note write", receipt)
        return self._confirmed(
            response,
            _note_identity,
            lambda result: result.id == note_id,
            "note write",
            receipt,
            "deleted" if is_delete else "updated",
        )


class UpdateNoteOperation(_NoteWrite[models.UpdateNoteInput]):
    """Replace the complete set of comments on one API-created note."""

    _definition = definitions.UPDATE_NOTE_DEFINITION

    async def invoke(self, call: Call, input: models.UpdateNoteInput) -> MutationAttempt[models.NoteIdentity]:
        """Validate and replace note comments."""
        if not _valid_ids(input.opportunity_id, input.note_id) or not input.values:
            return self._invalid("note ID or replacement comments are invalid")
        if not all(isinstance(value, str) and value.strip() for value in input.values):
            return self._invalid("note comment is blank")
        return await self._send(
            call,
            input.opportunity_id,
            input.note_id,
            {
                "values": [{"value": value} for value in input.values],
            },
        )


class DeleteNoteOperation(_NoteWrite[models.DeleteNoteInput]):
    """Remove an API-created note, including when it is already absent."""

    _definition = definitions.DELETE_NOTE_DEFINITION

    async def invoke(self, call: Call, input: models.DeleteNoteInput) -> MutationAttempt[models.NoteIdentity]:
        """Delete the requested note."""
        if not _valid_ids(input.opportunity_id, input.note_id):
            return self._invalid("note or opportunity ID is invalid")
        return await self._send(call, input.opportunity_id, input.note_id)


class UpdateInterviewOperation(_MutationOperation[models.UpdateInterviewInput, models.InterviewSummary]):
    """Replace the schedule of one externally managed interview."""

    _definition = definitions.UPDATE_INTERVIEW_DEFINITION
    _output = models.InterviewSummary

    async def invoke(
        self,
        call: Call,
        input: models.UpdateInterviewInput,
    ) -> MutationAttempt[models.InterviewSummary]:
        """Replace and confirm the interview identity and schedule."""
        if not _valid_opportunity_id(input.interview_id) or not _is_valid_interview(input):
            return self._invalid("interview schedule or IDs are invalid")
        receipt = _receipt(call, input.interview_id)
        path = _interview_path(input.opportunity_id, input.perform_as_user_id, input.interview_id)
        response = await self._client._request(call, "PUT", path, _interview_payload(input))
        failure = self._exchange_failure(response, receipt, "interview replacement")
        if failure is not None:
            return failure
        if response.status == 404:
            return self._not_found("interview", receipt)
        if response.status not in (200, 201):
            return self._rejected("interview replacement", receipt)
        expected = models.InterviewSummary(
            input.interview_id, input.panel_id, input.date, input.duration_minutes
        )
        return self._confirmed(
            response, _interview_write, lambda value: value == expected, "interview replacement", receipt
        )


class DeleteInterviewOperation(_MutationOperation[models.DeleteInterviewInput, models.InterviewIdentity]):
    """Remove an externally managed interview, including when it is already absent."""

    _definition = definitions.DELETE_INTERVIEW_DEFINITION
    _output = models.InterviewIdentity

    async def invoke(
        self,
        call: Call,
        input: models.DeleteInterviewInput,
    ) -> MutationAttempt[models.InterviewIdentity]:
        """Delete the requested interview."""
        if not _valid_ids(input.opportunity_id, input.interview_id, input.perform_as_user_id):
            return self._invalid("opportunity, interview, or actor ID is invalid")
        receipt = _receipt(call, input.interview_id)
        response = await self._client._request(
            call,
            "DELETE",
            _interview_path(
                input.opportunity_id,
                input.perform_as_user_id,
                input.interview_id,
            ),
        )
        failure = self._exchange_failure(response, receipt, "interview deletion")
        if failure is not None:
            return failure
        if response.status in (204, 404):
            return MutationAttempt.branch_result(
                "deleted", models.InterviewIdentity(input.interview_id), receipt
            )
        return self._rejected("interview deletion", receipt)


class UpdateUserOperation(_MutationOperation[models.UpdateUserInput, models.UserSummary]):
    """Replace a user's supplied profile fields and verify the resulting role."""

    _definition = definitions.UPDATE_USER_DEFINITION
    _output = models.UserSummary

    async def invoke(self, call: Call, input: models.UpdateUserInput) -> MutationAttempt[models.UserSummary]:
        """Send one absolute profile replacement."""
        if not (
            _valid_opportunity_id(input.id)
            and _valid_candidate_name(input.name)
            and _valid_email(input.email)
            and input.access_role.strip()
            and (not input.manager_id or _valid_opportunity_id(input.manager_id))
        ):
            return self._invalid("user ID, name, email, role, or manager is invalid")
        if not _valid_ids(*(input.linked_contact_ids or ())):
            return self._invalid("linked contact ID is invalid")
        receipt = _receipt(call, input.id)
        payload: dict[str, Any] = {"name": input.name, "email": input.email, "accessRole": input.access_role}
        payload.update(
            {
                key: value
                for key, value in (
                    ("externalDirectoryId", input.external_directory_id),
                    ("jobTitle", input.job_title),
                    ("managerId", input.manager_id),
                    ("linkedContactIds", input.linked_contact_ids),
                )
                if value
            }
        )
        response = await self._client._request(call, "PUT", f"/users/{input.id}", payload)
        failure = self._exchange_failure(response, receipt, "user replacement")
        if failure is not None:
            return failure
        if response.status == 404:
            return self._not_found("user", receipt)
        if response.status not in (200, 201):
            return self._rejected("user replacement", receipt)
        return self._confirmed(
            response,
            _user,
            lambda user: user.id == input.id and user.access_role == input.access_role,
            "user replacement",
            receipt,
        )


class _UserActivation(_MutationOperation[models.SetUserActivationInput, models.UserSummary]):
    _output = models.UserSummary
    _active: ClassVar[bool]

    async def invoke(
        self, call: Call, input: models.SetUserActivationInput
    ) -> MutationAttempt[models.UserSummary]:
        """Set and confirm the requested login state."""
        if not _valid_opportunity_id(input.id):
            return self._invalid("user ID is invalid")
        receipt = _receipt(call, input.id)
        path = f"/users/{input.id}"
        action = "reactivate" if self._active else "deactivate"
        response = await self._client._request(call, "POST", f"{path}/{action}")
        failure = self._exchange_failure(response, receipt, "user activation")
        if failure is not None:
            return failure
        if response.status == 404:
            return self._not_found("user", receipt)
        if response.status == 200:
            return self._confirmed(
                response,
                _user,
                lambda user: user.id == input.id and user.active == self._active,
                "user activation",
                receipt,
            )
        if response.status in (400, 409):
            current = await self._client._request(call, "GET", path)
            if current.status == 200 and not current.error:
                try:
                    user = _user(_data(current.body))
                    if user.active == self._active:
                        return MutationAttempt.branch_result("updated", user, receipt)
                except (ValueError, TypeError, RecursionError):
                    pass
        return self._rejected("user activation", receipt)


class DeactivateUserOperation(_UserActivation):
    """Disable login for one Lever user."""

    _definition = definitions.DEACTIVATE_USER_DEFINITION
    _active = False


class ReactivateUserOperation(_UserActivation):
    """Restore login for one Lever user."""

    _definition = definitions.REACTIVATE_USER_DEFINITION
    _active = True


def _receipt(call: Call, provider_id: str) -> Receipt:
    return Receipt(call_id=call.id, provider="lever", provider_object_id=provider_id)


def _data(body: bytes) -> Any:
    return _object(json.loads(body)).get("data")


def _archive_state(body: bytes, opportunity_id: str) -> models.OpportunityArchiveState:
    data = _object(_data(body))
    reason, timestamp = data.get("archiveReason"), data.get("archivedAt")
    if data.get("id") != opportunity_id:
        raise ValueError("invalid opportunity identity")
    if reason is None and timestamp is None:
        return models.OpportunityArchiveState(opportunity_id, False, "")
    if type(timestamp) is not int or not -(2**63) <= timestamp < 2**63:
        raise ValueError("invalid archive timestamp")
    return models.OpportunityArchiveState(opportunity_id, True, _id(reason))


def _note_identity(data: object) -> models.NoteIdentity:
    return models.NoteIdentity(_id(_object(data).get("noteId")))


def _interview_write(data: object) -> models.InterviewSummary:
    records = _object(data).get("data")
    if not isinstance(records, list) or len(records) != 1:
        raise ValueError("expected exactly one interview")
    return _interview(records[0])


def _valid_ids(*values: object) -> bool:
    return all(_valid_opportunity_id(value) for value in values)


def _valid_candidate_name(value: object) -> bool:
    return (
        isinstance(value, str)
        and bool(value)
        and value.strip() == value
        and not re.search(r"[\x00-\x1f\x7f-\x9f\ud800-\udfff]", value)
        and len(value.encode()) <= 255
    )


def _is_valid_interview(input: models.CreateInterviewInput | models.UpdateInterviewInput) -> bool:
    return (
        _valid_ids(input.opportunity_id, input.perform_as_user_id, input.panel_id)
        and bool(input.interviewer_ids)
        and _valid_ids(*input.interviewer_ids)
        and type(input.date) is int
        and 0 < input.date < 2**63
        and type(input.duration_minutes) is int
        and 0 < input.duration_minutes < 2**63
    )


def _interview_payload(input: models.CreateInterviewInput | models.UpdateInterviewInput) -> dict[str, Any]:
    interviewer_ids: Sequence[str] = input.interviewer_ids or ()
    payload = {
        "panel": input.panel_id,
        "interviewers": [{"id": id} for id in interviewer_ids],
        "date": input.date,
        "duration": input.duration_minutes,
    }
    payload.update(
        {
            key: value
            for key, value in (
                ("subject", input.subject),
                ("note", input.note),
                ("location", input.location),
            )
            if value
        }
    )
    return payload


def _interview_path(opportunity_id: str, actor_id: str, interview_id: str = "") -> str:
    path = f"/opportunities/{opportunity_id}/interviews"
    if interview_id:
        path += f"/{interview_id}"
    return _with_query(path, {"perform_as": actor_id})
