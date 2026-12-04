# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Lever creates with Go-compatible durable dispatch and bounded resends."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any, ClassVar, Protocol, TypeVar
from urllib.parse import quote

from dex_connectors.sdk import Call, FailureKind, MutationAttempt, Receipt
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from . import models
from ._generated import definitions
from .client import _Exchange, _valid_opportunity_id
from .mutations import (
    _data,
    _interview_path,
    _interview_payload,
    _interview_write,
    _is_valid_interview,
    _MutationOperation,
    _note_identity,
    _receipt,
    _valid_candidate_name,
)
from .queries import _id, _interview, _note, _object, _posting, _user, _valid_email, _with_query


class _Identified(Protocol):
    @property
    def id(self) -> str: ...


_Input = TypeVar("_Input")
_Output = TypeVar("_Output", bound=_Identified)


@dataclass(frozen=True, slots=True)
class _CreateRequest:
    path: str
    payload: dict[str, Any]
    readback_path: str


class _LimitedCreate(_MutationOperation[_Input, _Output]):
    _accepted_status: ClassVar[int | None] = 201
    _use_transport_delay: ClassVar[bool] = False
    _fail_closed_kind: ClassVar[FailureKind] = FailureKind.TRANSPORT
    _retry_missing_provider_id: ClassVar[bool] = False
    _missing_at_cap_is_uncertain: ClassVar[bool] = False
    _receipt_on_invalid_fence: ClassVar[bool] = True
    _read_back_before_fail_closed: ClassVar[bool] = False

    async def _create(
        self,
        call: Call,
        input: _Input,
        request: _CreateRequest,
    ) -> MutationAttempt[_Output]:
        receipt = _receipt(call, "")
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return self._branch(
                "defect",
                FailureKind.LOCAL_DEFECT,
                "Lever create checkpoint could not be initialized",
                receipt if self._receipt_on_invalid_fence else Receipt(),
            )
        decision = await fence.decide()
        is_fail_closed = decision.kind == DecisionKind.FAIL_CLOSED
        if is_fail_closed and not self._read_back_before_fail_closed:
            return self._retry(self._fail_closed_kind, "Lever create checkpoint is unreadable")
        marker = decision.marker
        if marker is not None and marker.provider_id:
            saved_id = marker.provider_id
            readback = await self._client._request(
                call, "GET", f"{request.readback_path}/{quote(saved_id, safe='')}"
            )
            if readback.status == 200 and not readback.error:
                result = self._decode(readback, input, readback=True)
                if result is not None and result.id == saved_id:
                    return MutationAttempt.branch_result("created", result, _receipt(call, result.id))
            missing = readback.status == 404
            if (
                missing
                and self._missing_at_cap_is_uncertain
                and decision.kind == DecisionKind.READ_BACK_REQUIRED
            ):
                return self._uncertain(
                    FailureKind.TRANSPORT, "Lever create read-back did not find the saved ID", receipt
                )
            if not (missing and self._retry_missing_provider_id):
                return self._retry(
                    FailureKind.AVAILABILITY, "Lever create read-back is unavailable", readback.retry_after
                )
        if is_fail_closed:
            return self._retry(self._fail_closed_kind, "Lever create checkpoint is unreadable")
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return self._uncertain(
                FailureKind.TRANSPORT, "Lever create could not be confirmed at the send cap", receipt
            )
        prior = decision.prior_send_upper_bound or 0

        async def send(_: datetime) -> _Exchange:
            return await self._client._request(call, "POST", request.path, request.payload)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return self._retry(FailureKind.AVAILABILITY, "Lever create send claim was not durable")
        except TimeoutError:
            return self._unknown(call, prior, FailureKind.TRANSPORT, receipt)
        if response.status in (429, 503):
            if not await _record_resend(fence):
                return self._retry(FailureKind.AVAILABILITY, "Lever retry checkpoint unavailable")
            kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
            return self._retry(kind, "Lever temporarily refused creation", response.retry_after)
        if response.error == "credential":
            if prior:
                return self._uncertain(
                    FailureKind.AUTHENTICATION, "credentials unavailable after a possible create", receipt
                )
            return self._branch(
                "defect", FailureKind.AUTHENTICATION, "Lever credentials are unavailable", receipt
            )
        if response.error or response.status == 408 or response.status >= 500:
            return self._unknown(
                call,
                prior,
                FailureKind.TRANSPORT,
                receipt,
                response.retry_after if self._use_transport_delay else 0,
            )
        accepted = (
            200 <= response.status < 300
            if self._accepted_status is None
            else response.status == self._accepted_status
        )
        if not accepted:
            if _definite_refusal(response):
                if prior:
                    return self._uncertain(FailureKind.TRANSPORT, "Lever write outcome is unknown", receipt)
                if not await _record_resend(fence):
                    return self._retry(FailureKind.TRANSPORT, "Lever refusal checkpoint unavailable")
                return self._rejected("the create request", receipt)
            return self._unknown(call, prior, FailureKind.TRANSPORT, receipt, response.retry_after)
        result = self._decode(response, input, readback=False)
        if result is None:
            return self._unknown(call, prior, FailureKind.PROTOCOL, receipt)
        try:
            await fence.record_provider_id(result.id)
        except (CheckpointError, DispatchNotAllowedError):
            return self._retry(FailureKind.AVAILABILITY, "Lever provider ID checkpoint unavailable")
        return MutationAttempt.branch_result("created", result, _receipt(call, result.id))

    def _decode(self, response: _Exchange, input: _Input, *, readback: bool) -> _Output | None:
        try:
            return self._project(_data(response.body), input, readback=readback)
        except (ValueError, TypeError, RecursionError):
            return None

    def _project(self, value: object, input: _Input, *, readback: bool) -> _Output | None:
        raise NotImplementedError

    def _unknown(
        self,
        call: Call,
        prior: int,
        kind: FailureKind,
        receipt: Receipt,
        delay: float = 0,
    ) -> MutationAttempt[_Output]:
        if prior + 1 < call.max_sends:
            return self._retry(kind, "Lever creation outcome is unknown", delay)
        return self._uncertain(kind, "Lever creation outcome is unknown at the send cap", receipt)

    def _uncertain(self, kind: FailureKind, message: str, receipt: Receipt) -> MutationAttempt[_Output]:
        return MutationAttempt.uncertain(self._output(), self._failure(kind, message), receipt)


class CreateOpportunityOperation(_LimitedCreate[models.CreateOpportunityInput, models.CreatedOpportunity]):
    """Create one candidate opportunity with bounded dispatch."""

    _definition = definitions.CREATE_OPPORTUNITY_DEFINITION
    _output = models.CreatedOpportunity
    _accepted_status = None
    _use_transport_delay = True
    _fail_closed_kind = FailureKind.LOCAL_DEFECT
    _retry_missing_provider_id = True
    _receipt_on_invalid_fence = False

    async def invoke(
        self, call: Call, input: models.CreateOpportunityInput
    ) -> MutationAttempt[models.CreatedOpportunity]:
        """Create and confirm an opportunity identity."""
        if (
            not _valid_opportunity_id(input.perform_as_user_id)
            or not _valid_candidate_name(input.name)
            or not _valid_email(input.email)
        ):
            return self._invalid("performing user, candidate name, or email is invalid")
        return await self._create(
            call,
            input,
            _CreateRequest(
                _with_query("/opportunities", {"perform_as": input.perform_as_user_id}),
                {"name": input.name, "emails": [input.email]},
                "/opportunities",
            ),
        )

    def _project(
        self,
        value: object,
        input: models.CreateOpportunityInput,
        *,
        readback: bool,
    ) -> models.CreatedOpportunity:
        return models.CreatedOpportunity(_id(_object(value).get("id")))


class CreatePostingOperation(_LimitedCreate[models.CreatePostingInput, models.Posting]):
    """Create one draft posting with required categories."""

    _definition = definitions.CREATE_POSTING_DEFINITION
    _output = models.Posting
    _use_transport_delay = True
    _receipt_on_invalid_fence = False

    async def invoke(self, call: Call, input: models.CreatePostingInput) -> MutationAttempt[models.Posting]:
        """Create and confirm the posting title and identity."""
        if not _valid_opportunity_id(input.perform_as_user_id) or not all(
            _valid_candidate_name(value)
            for value in (input.title, input.team, input.department, input.location)
        ):
            return self._invalid("posting title, categories, or actor is invalid")
        return await self._create(
            call,
            input,
            _CreateRequest(
                _with_query("/postings", {"perform_as": input.perform_as_user_id}),
                {
                    "text": input.title,
                    "state": "draft",
                    "categories": {
                        "team": input.team,
                        "department": input.department,
                        "location": input.location,
                    },
                },
                "/postings",
            ),
        )

    def _project(
        self, value: object, input: models.CreatePostingInput, *, readback: bool
    ) -> models.Posting | None:
        result = _posting(value)
        return result if result.title == input.title else None


class CreateNoteOperation(_LimitedCreate[models.CreateNoteInput, models.NoteIdentity]):
    """Create one note and return only its identity."""

    _definition = definitions.CREATE_NOTE_DEFINITION
    _output = models.NoteIdentity

    async def invoke(self, call: Call, input: models.CreateNoteInput) -> MutationAttempt[models.NoteIdentity]:
        """Create and confirm a new note."""
        if not _valid_opportunity_id(input.opportunity_id) or not input.value.strip():
            return self._invalid("opportunity ID or note text is invalid")
        path = f"/opportunities/{input.opportunity_id}/notes"
        return await self._create(call, input, _CreateRequest(path, {"value": input.value}, path))

    def _project(
        self, value: object, input: models.CreateNoteInput, *, readback: bool
    ) -> models.NoteIdentity:
        return models.NoteIdentity(_note(value).id) if readback else _note_identity(value)


class CreateInterviewOperation(_LimitedCreate[models.CreateInterviewInput, models.InterviewSummary]):
    """Schedule one interview on an externally managed panel."""

    _definition = definitions.CREATE_INTERVIEW_DEFINITION
    _output = models.InterviewSummary

    async def invoke(
        self, call: Call, input: models.CreateInterviewInput
    ) -> MutationAttempt[models.InterviewSummary]:
        """Create and confirm the interview schedule."""
        if not _is_valid_interview(input):
            return self._invalid("interview schedule or IDs are invalid")
        return await self._create(
            call,
            input,
            _CreateRequest(
                _interview_path(input.opportunity_id, input.perform_as_user_id),
                _interview_payload(input),
                f"/opportunities/{input.opportunity_id}/interviews",
            ),
        )

    def _project(
        self,
        value: object,
        input: models.CreateInterviewInput,
        *,
        readback: bool,
    ) -> models.InterviewSummary | None:
        result = _interview(value) if readback else _interview_write(value)
        if (result.panel_id, result.date, result.duration_minutes) != (
            input.panel_id,
            input.date,
            input.duration_minutes,
        ):
            return None
        return result


class CreateUserOperation(_LimitedCreate[models.CreateUserInput, models.UserSummary]):
    """Create one Lever user with the requested access role."""

    _definition = definitions.CREATE_USER_DEFINITION
    _output = models.UserSummary
    _missing_at_cap_is_uncertain = True
    _read_back_before_fail_closed = True

    async def invoke(self, call: Call, input: models.CreateUserInput) -> MutationAttempt[models.UserSummary]:
        """Create and confirm the user's role and identity."""
        if (
            not _valid_candidate_name(input.name)
            or not _valid_email(input.email)
            or not input.access_role.strip()
        ):
            return self._invalid("user name, email, or role is invalid")
        payload = {"name": input.name, "email": input.email, "accessRole": input.access_role}
        return await self._create(call, input, _CreateRequest("/users", payload, "/users"))

    def _project(
        self, value: object, input: models.CreateUserInput, *, readback: bool
    ) -> models.UserSummary | None:
        result = _user(value)
        return result if result.access_role == input.access_role else None


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


_JSON_WHITESPACE = re.compile(r"[ \t\r\n]*")
_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))


def _definite_refusal(response: _Exchange) -> bool:
    if response.status not in _REFUSAL_STATUSES:
        return False
    try:
        fields = _raw_fields(response.body)
    except (ValueError, TypeError, RecursionError):
        return False
    if any(fields.get(key) == "true" for key in ("success", "accepted")):
        return False
    if any(fields.get(key) not in (None, "null", "{}") for key in ("id", "content", "data")):
        return False
    return any(
        fields.get(key) not in (None, "null", '""', "[]", "{}") for key in ("error", "errors", "message")
    )


def _raw_fields(body: bytes) -> dict[str, str]:
    # Go retains the provider's exact JSON tokens when testing refusal fields.
    text = body.decode("utf-8").strip(" \t\r\n")
    if not isinstance(json.loads(text, parse_constant=_reject_non_json_number), dict):
        return {}
    decoder = json.JSONDecoder()
    fields = {}
    position = _skip_json_space(text, 1)
    while text[position] != "}":
        key, position = decoder.raw_decode(text, position)
        start = _skip_json_space(text, _skip_json_space(text, position) + 1)
        _, end = decoder.raw_decode(text, start)
        fields[key] = text[start:end]
        position = _skip_json_space(text, end)
        if text[position] == ",":
            position = _skip_json_space(text, position + 1)
    return fields


def _reject_non_json_number(value: str) -> None:
    raise ValueError(f"invalid JSON number: {value}")


def _skip_json_space(text: str, position: int) -> int:
    match = _JSON_WHITESPACE.match(text, position)
    return match.end() if match is not None else position
