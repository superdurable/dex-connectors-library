# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Lever Data API reads and selected response projections."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from ipaddress import ip_address
from typing import Any, ClassVar, Generic, TypeGuard, TypeVar
from urllib.parse import urlencode

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt

from . import models
from ._generated import definitions
from .client import Client, _valid_opportunity_id

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_POSTING_STATES = frozenset(("published", "internal", "closed", "draft", "pending", "rejected"))
_MAIL_ATOM = r"[^\x00-\x20\x7f()<>\[\]:;@\\,.\x22]+"
_MAIL_DOT_ATOM = re.compile(rf"{_MAIL_ATOM}(?:\.{_MAIL_ATOM})*")


class _ReadOperation(Generic[_Input, _Output]):
    _definition: ClassVar[QueryDefinition]
    _output: Callable[[], _Output]
    _input_error: ClassVar[str]
    _is_list: ClassVar[bool] = False

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated query contract."""
        return self._definition

    def _path(self, input: _Input) -> str | None:
        raise NotImplementedError

    def _decode(self, body: dict[str, Any]) -> _Output:
        raise NotImplementedError

    async def invoke(self, call: Call, input: _Input) -> QueryAttempt[_Output]:
        """Validate the request and classify the bounded response."""
        path = self._path(input)
        if path is None:
            return self._branch("defect", FailureKind.VALIDATION, self._input_error)
        exchange = await self._client._request(call, "GET", path)
        if exchange.error == "credential":
            return self._branch("defect", FailureKind.AUTHENTICATION, "Lever credentials are unavailable")
        if exchange.error == "request":
            return self._retry(FailureKind.TRANSPORT, "Lever request failed")
        if exchange.status == 429:
            return self._retry(FailureKind.RATE_LIMIT, "Lever rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "Lever is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404 and not self._is_list:
            return self._branch("notFound", FailureKind.NOT_FOUND, "Lever did not find the resource")
        if exchange.status != 200:
            return self._branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, f"Lever rejected HTTP {exchange.status}"
            )
        if exchange.error == "too_large":
            return self._branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Lever response exceeded the configured limit",
            )
        if exchange.error:
            return self._retry(FailureKind.TRANSPORT, "Lever response was interrupted")
        try:
            output = self._decode(_object(json.loads(exchange.body)))
        except (ValueError, TypeError, RecursionError):
            return self._branch(
                "invalidResponse", FailureKind.PROTOCOL, "Lever returned invalid resource JSON"
            )
        return QueryAttempt.branch_result("listed" if self._is_list else "found", output, Receipt())

    def _branch(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, self._output(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[_Output]:
        return QueryAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "lever", self._definition.operation.operation_id, message)


class ListOpportunitiesOperation(_ReadOperation[models.ListOpportunitiesInput, models.OpportunitiesPage]):
    """List one filtered page of candidate opportunities."""

    _definition = definitions.LIST_OPPORTUNITIES_DEFINITION
    _output = models.OpportunitiesPage
    _input_error = "opportunity filter is invalid"
    _is_list = True

    def _path(self, input: models.ListOpportunitiesInput) -> str | None:
        if (
            type(input.limit) is not int
            or not 0 <= input.limit <= 100
            or not _valid_cursor(input.offset)
            or input.email != ""
            and not _valid_email(input.email)
            or input.stage_id != ""
            and not _valid_opportunity_id(input.stage_id)
        ):
            return None
        return _with_query(
            "/opportunities",
            {
                "email": input.email,
                "limit": str(input.limit) if input.limit else "",
                "offset": input.offset,
                "stage_id": input.stage_id,
            },
        )

    def _decode(self, body: dict[str, Any]) -> models.OpportunitiesPage:
        next_offset = body.get("next")
        if next_offset is None:
            next_offset = ""
        if (
            not _valid_cursor(next_offset)
            or type(body.get("hasNext")) is not bool
            or body["hasNext"] != bool(next_offset)
        ):
            raise ValueError("invalid opportunity cursor")
        return models.OpportunitiesPage(
            tuple(_opportunity(entry) for entry in _array(body.get("data"))), next_offset
        )


class GetPostingOperation(_ReadOperation[models.GetPostingInput, models.Posting]):
    """Read one posting's title and state."""

    _definition = definitions.GET_POSTING_DEFINITION
    _output = models.Posting
    _input_error = "posting ID is invalid"

    def _path(self, input: models.GetPostingInput) -> str | None:
        return f"/postings/{input.id}" if _valid_opportunity_id(input.id) else None

    def _decode(self, body: dict[str, Any]) -> models.Posting:
        return _posting(body.get("data"))


class ListPostingsOperation(_ReadOperation[models.ListPostingsInput, models.PostingsPage]):
    """List visible postings with an optional state filter."""

    _definition = definitions.LIST_POSTINGS_DEFINITION
    _output = models.PostingsPage
    _input_error = "posting state is invalid"
    _is_list = True

    def _path(self, input: models.ListPostingsInput) -> str | None:
        if input.state != "" and not _valid_posting_state(input.state):
            return None
        return _with_query("/postings", {"state": input.state})

    def _decode(self, body: dict[str, Any]) -> models.PostingsPage:
        return models.PostingsPage(tuple(_posting(entry) for entry in _array(body.get("data"))))


class GetNoteOperation(_ReadOperation[models.GetNoteInput, models.NoteSummary]):
    """Read one note's metadata without exposing candidate note text."""

    _definition = definitions.GET_NOTE_DEFINITION
    _output = models.NoteSummary
    _input_error = "note or opportunity ID is invalid"

    def _path(self, input: models.GetNoteInput) -> str | None:
        if not _valid_opportunity_id(input.opportunity_id) or not _valid_opportunity_id(input.note_id):
            return None
        return f"/opportunities/{input.opportunity_id}/notes/{input.note_id}"

    def _decode(self, body: dict[str, Any]) -> models.NoteSummary:
        return _note(body.get("data"))


class ListNotesOperation(_ReadOperation[models.ListNotesInput, models.NotesPage]):
    """List note metadata for one opportunity."""

    _definition = definitions.LIST_NOTES_DEFINITION
    _output = models.NotesPage
    _input_error = "opportunity ID is invalid"
    _is_list = True

    def _path(self, input: models.ListNotesInput) -> str | None:
        return (
            f"/opportunities/{input.opportunity_id}/notes"
            if _valid_opportunity_id(input.opportunity_id)
            else None
        )

    def _decode(self, body: dict[str, Any]) -> models.NotesPage:
        return models.NotesPage(tuple(_note(entry) for entry in _array(body.get("data"))))


class GetInterviewOperation(_ReadOperation[models.GetInterviewInput, models.InterviewSummary]):
    """Read one interview's non-content scheduling metadata."""

    _definition = definitions.GET_INTERVIEW_DEFINITION
    _output = models.InterviewSummary
    _input_error = "opportunity or interview ID is invalid"

    def _path(self, input: models.GetInterviewInput) -> str | None:
        if not _valid_opportunity_id(input.opportunity_id) or not _valid_opportunity_id(input.interview_id):
            return None
        return f"/opportunities/{input.opportunity_id}/interviews/{input.interview_id}"

    def _decode(self, body: dict[str, Any]) -> models.InterviewSummary:
        return _interview(body.get("data"))


class ListInterviewsOperation(_ReadOperation[models.ListInterviewsInput, models.InterviewsPage]):
    """List scheduling metadata for one opportunity."""

    _definition = definitions.LIST_INTERVIEWS_DEFINITION
    _output = models.InterviewsPage
    _input_error = "opportunity ID is invalid"
    _is_list = True

    def _path(self, input: models.ListInterviewsInput) -> str | None:
        return (
            f"/opportunities/{input.opportunity_id}/interviews"
            if _valid_opportunity_id(input.opportunity_id)
            else None
        )

    def _decode(self, body: dict[str, Any]) -> models.InterviewsPage:
        return models.InterviewsPage(tuple(_interview(entry) for entry in _array(body.get("data"))))


class GetUserOperation(_ReadOperation[models.GetUserInput, models.UserSummary]):
    """Read one user's role and activation state."""

    _definition = definitions.GET_USER_DEFINITION
    _output = models.UserSummary
    _input_error = "user ID is invalid"

    def _path(self, input: models.GetUserInput) -> str | None:
        return f"/users/{input.id}" if _valid_opportunity_id(input.id) else None

    def _decode(self, body: dict[str, Any]) -> models.UserSummary:
        return _user(body.get("data"))


class ListUsersOperation(_ReadOperation[models.ListUsersInput, models.UsersPage]):
    """List users' roles and activation states with optional filters."""

    _definition = definitions.LIST_USERS_DEFINITION
    _output = models.UsersPage
    _input_error = "email filter is invalid"
    _is_list = True

    def _path(self, input: models.ListUsersInput) -> str | None:
        if input.email != "" and not _valid_email(input.email):
            return None
        return _with_query(
            "/users",
            {"email": input.email, "includeDeactivated": "true" if input.include_deactivated else ""},
        )

    def _decode(self, body: dict[str, Any]) -> models.UsersPage:
        return models.UsersPage(tuple(_user(entry) for entry in _array(body.get("data"))))


def _opportunity(value: object) -> models.OpportunityStage:
    data = _object(value)
    return models.OpportunityStage(_id(data.get("id")), _nonblank(data.get("name")), _id(data.get("stage")))


def _posting(value: object) -> models.Posting:
    data = _object(value)
    state = data.get("state")
    if not _valid_posting_state(state):
        raise ValueError("invalid posting state")
    return models.Posting(_id(data.get("id")), _nonblank(data.get("text")), state)


def _note(value: object) -> models.NoteSummary:
    data = _object(value)
    return models.NoteSummary(
        _id(data.get("id")), _positive_int64(data.get("createdAt")), len(_array(data.get("fields")))
    )


def _interview(value: object) -> models.InterviewSummary:
    data = _object(value)
    return models.InterviewSummary(
        _id(data.get("id")),
        _id(data.get("panel")),
        _positive_int64(data.get("date")),
        _positive_int64(data.get("duration")),
    )


def _user(value: object) -> models.UserSummary:
    data = _object(value)
    deactivated = data.get("deactivatedAt")
    if deactivated is not None and (type(deactivated) is not int or not -(2**63) <= deactivated < 2**63):
        raise ValueError("invalid deactivation time")
    return models.UserSummary(_id(data.get("id")), _nonblank(data.get("accessRole")), deactivated is None)


def _object(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected a Lever object")
    return value


def _array(value: object) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError("expected a Lever list")
    return value


def _id(value: object) -> str:
    if not isinstance(value, str) or not _valid_opportunity_id(value):
        raise ValueError("invalid Lever ID")
    return value


def _nonblank(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("missing Lever string")
    return value


def _positive_int64(value: object) -> int:
    if type(value) is not int or not 0 < value < 2**63:
        raise ValueError("invalid positive Lever integer")
    return value


def _valid_posting_state(value: object) -> TypeGuard[str]:
    return isinstance(value, str) and value in _POSTING_STATES


def _valid_cursor(value: object) -> bool:
    return (
        isinstance(value, str)
        and not re.search(r"[\x00-\x1f\x7f-\x9f\ud800-\udfff]", value)
        and len(value.encode()) <= 2048
    )


def _valid_email(value: object) -> bool:
    if (
        not isinstance(value, str)
        or value.strip() != value
        or re.search(r"[\ud800-\udfff]", value)
        or len(value.encode()) > 320
    ):
        return False
    local, _, domain = value.partition("@")
    if not _MAIL_DOT_ATOM.fullmatch(local):
        return False
    if _MAIL_DOT_ATOM.fullmatch(domain):
        return True
    if not (domain.startswith("[") and domain.endswith("]")) or "%" in domain:
        return False
    try:
        ip_address(domain[1:-1])
    except ValueError:
        return False
    return True


def _with_query(path: str, params: dict[str, str]) -> str:
    query = urlencode([(key, value) for key, value in sorted(params.items()) if value])
    return f"{path}?{query}" if query else path
