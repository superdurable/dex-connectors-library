# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Ashby metadata lookups, searches, and cursor-based listing."""

from __future__ import annotations

import json
from collections.abc import Callable
from ipaddress import ip_address
from typing import TYPE_CHECKING, Generic, TypeVar, cast

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt

from ._generated import definitions, models
from .client import _valid_candidate_id

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Item = TypeVar("_Item")
_TRIM_ERROR_CODE = {"listCandidateNotes", "listCandidateProjects", "searchCandidates", "listCandidates"}
_ADDRESS_SPECIALS = r"()<>[]:;@\","


class _Query(Generic[_Input, _Output]):
    def __init__(
        self,
        client: Client,
        definition: QueryDefinition,
        path: str,
        empty: Callable[[], _Output],
        request: Callable[[_Input], dict[str, object]],
        decode: Callable[[dict[str, object]], _Output],
        branch: str,
    ) -> None:
        self._client = client
        self._definition = definition
        self._path = path
        self._empty = empty
        self._request = request
        self._decode = decode
        self._branch = branch

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self._definition

    async def invoke(self, call: Call, input: _Input) -> QueryAttempt[_Output]:
        """Validate inputs and classify the response without returning private fields."""
        try:
            request = self._request(input)
        except ValueError:
            return self._terminal("defect", FailureKind.VALIDATION, "Ashby query input is invalid")
        response = await self._client._post(call, self._path, request)
        if response.error == "credential":
            return self._terminal("defect", FailureKind.AUTHENTICATION, "Ashby credentials are unavailable")
        if response.error == "request":
            return self._retry(FailureKind.TRANSPORT, "Ashby query failed")
        if response.status == 429:
            return self._retry(FailureKind.RATE_LIMIT, "Ashby rate limited the query", response.retry_after)
        if response.status == 408 or response.status >= 500:
            return self._retry(FailureKind.AVAILABILITY, "Ashby query unavailable", response.retry_after)
        if response.status != 200:
            return self._terminal(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Ashby rejected the query"
            )
        if response.error == "too_large":
            return self._terminal(
                "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "Ashby response exceeded its limit"
            )
        if response.error:
            return self._retry(FailureKind.TRANSPORT, "Ashby response interrupted")
        try:
            document = _object(json.loads(response.body))
            if document.get("success") is False:
                code = _text(_object(document.get("errorInfo")), "code")
                if self._definition.operation.operation_id in _TRIM_ERROR_CODE:
                    code = code.strip()
                if not code:
                    raise ValueError("Ashby error code missing")
                return self._terminal(
                    "providerRejected", FailureKind.PROVIDER_REJECTION, "Ashby rejected the query"
                )
            if document.get("success") is not True:
                raise ValueError("Ashby confirmation missing")
            output = self._decode(document)
        except ValueError:
            return self._terminal("invalidResponse", FailureKind.PROTOCOL, "Ashby query response is invalid")
        return QueryAttempt.branch_result(self._branch, output, Receipt())

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[_Output]:
        return QueryAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "ashby", self._definition.operation.operation_id, message)


def _id_request(field: str, identity: str) -> dict[str, object]:
    if not _valid_candidate_id(identity):
        raise ValueError("Ashby identity is not a UUID")
    return {field: identity}


def _page_request(cursor: str, limit: int, *, default_limit: int = 0) -> dict[str, object]:
    _validate_limit(limit)
    if len(cursor.encode("utf-8")) > 1024:
        raise ValueError("Ashby cursor is too long")
    request: dict[str, object] = {}
    if cursor:
        request["cursor"] = cursor
    if limit or default_limit:
        request["limit"] = limit or default_limit
    return request


def _validate_limit(limit: int) -> None:
    if type(limit) is not int or not 0 <= limit <= 100:
        raise ValueError("Ashby limit is invalid")


def _job_search_request(input: models.SearchJobsInput) -> dict[str, object]:
    if (
        not (input.title.strip() or input.requisition_id.strip())
        or len(input.title.encode()) > 512
        or len(input.requisition_id.encode()) > 256
    ):
        raise ValueError("Ashby job search is invalid")
    return _search_request(input.limit, title=input.title, requisitionId=input.requisition_id)


def _candidate_search_request(input: models.SearchCandidatesInput) -> dict[str, object]:
    if (
        not (input.name.strip() or input.email.strip())
        or len(input.name.encode()) > 512
        or len(input.email.encode()) > 320
        or (input.email and not _valid_email(input.email))
    ):
        raise ValueError("Ashby candidate search is invalid")
    return _search_request(input.limit, name=input.name, email=input.email)


def _search_request(limit: int, **fields: str) -> dict[str, object]:
    _validate_limit(limit)
    request: dict[str, object] = {key: value for key, value in fields.items() if value}
    if limit:
        request["limit"] = limit
    return request


def _valid_email(value: str) -> bool:
    local, separator, domain = value.partition("@")
    if not separator or not _dot_atom(local):
        return False
    if domain.startswith("[") and domain.endswith("]"):
        literal = domain[1:-1]
        if "%" in literal:
            return False
        try:
            ip_address(literal)
        except ValueError:
            return False
        return True
    return _dot_atom(domain)


def _dot_atom(value: str) -> bool:
    return all(
        part and all(ord(ch) >= 128 or ("!" <= ch <= "~" and ch not in _ADDRESS_SPECIALS) for ch in part)
        for part in value.split(".")
    )


def _object(raw: object) -> dict[str, object]:
    if not isinstance(raw, dict):
        raise ValueError("Ashby JSON object missing")
    return cast(dict[str, object], raw)


def _text(row: dict[str, object], key: str, required: bool = False) -> str:
    value = row.get(key)
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and not value):
        raise ValueError("Ashby text field invalid")
    return value


def _uuid(row: dict[str, object], key: str, optional: bool = False) -> str:
    identity = _text(row, key)
    if not _valid_candidate_id(identity) and not (optional and identity == ""):
        raise ValueError("Ashby UUID field invalid")
    return identity


def _bool(row: dict[str, object], key: str) -> bool:
    value = row.get(key)
    if value is None:
        return False
    if not isinstance(value, bool):
        raise ValueError("Ashby boolean field invalid")
    return value


def _records(document: dict[str, object], decode: Callable[[object], _Item]) -> tuple[_Item, ...]:
    values = document.get("results")
    if not isinstance(values, list):
        raise ValueError("Ashby result list missing")
    return tuple(decode(value) for value in values)


def _page(
    document: dict[str, object], decode: Callable[[object], _Item]
) -> tuple[tuple[_Item, ...], str, bool]:
    cursor, more = _text(document, "nextCursor"), _bool(document, "moreDataAvailable")
    if more and not cursor:
        raise ValueError("Ashby continuation cursor missing")
    return _records(document, decode), cursor, more


def _application(raw: object) -> models.ApplicationSummary:
    row = _object(raw)
    status = _text(row, "status")
    if status not in ("Lead", "Active", "Archived", "Hired"):
        raise ValueError("Ashby application status invalid")
    return models.ApplicationSummary(
        _uuid(row, "id"),
        _uuid(_object(row.get("candidate")), "id"),
        _uuid(_object(row.get("job")), "id"),
        _uuid(_object(row.get("currentInterviewStage")), "id"),
        status,
        _text(row, "createdAt", True),
        _text(row, "updatedAt", True),
    )


def _feedback(raw: object) -> models.ApplicationFeedbackSummary:
    row = _object(raw)
    return models.ApplicationFeedbackSummary(
        _uuid(row, "id"),
        _uuid(row, "applicationId"),
        _uuid(row, "interviewId", True),
        _uuid(row, "interviewEventId", True),
        _text(row, "submittedAt", True),
    )


def _interview(raw: object) -> models.InterviewSummary:
    row = _object(raw)
    type = _text(row, "type")
    if type not in ("Assessment", "Interview", "InterviewWithoutSchedule", "TakeHome", "Debrief"):
        raise ValueError("Ashby interview type invalid")
    return models.InterviewSummary(
        _uuid(row, "id"),
        _text(row, "title", True),
        type,
        _uuid(row, "jobId", True),
    )


def _schedule(raw: object) -> models.InterviewScheduleSummary:
    row = _object(raw)
    return models.InterviewScheduleSummary(
        _uuid(row, "id"),
        _uuid(row, "applicationId"),
        _uuid(row, "interviewStageId"),
        _text(row, "status", True),
        _text(row, "createdAt", True),
        _text(row, "updatedAt", True),
    )


def _job(raw: object) -> models.JobSummary:
    row = _object(raw)
    status = _text(row, "status")
    if status not in ("Draft", "Open", "Closed", "Archived"):
        raise ValueError("Ashby job status invalid")
    title = _text(row, "title")
    if not title.strip():
        raise ValueError("Ashby job title missing")
    return models.JobSummary(
        _uuid(row, "id"),
        title,
        status,
        _text(row, "createdAt", True),
        _text(row, "updatedAt", True),
    )


def _note(raw: object) -> models.CandidateNoteSummary:
    row = _object(raw)
    return models.CandidateNoteSummary(
        _uuid(row, "id"),
        _text(row, "createdAt", True),
        _bool(row, "isPrivate"),
    )


def _project(raw: object) -> models.CandidateProjectSummary:
    row = _object(raw)
    title = _text(row, "title")
    if not title.strip():
        raise ValueError("Ashby project title missing")
    return models.CandidateProjectSummary(
        _uuid(row, "id"),
        title,
        _text(row, "createdAt", True),
        _bool(row, "isArchived"),
    )


def _candidate(raw: object, *, require_timestamps: bool = False) -> models.CandidateProfile:
    row = _object(raw)
    name = _text(row, "name")
    if not name.strip():
        raise ValueError("Ashby candidate name missing")
    return models.CandidateProfile(
        _uuid(row, "id"),
        name,
        _text(row, "createdAt", require_timestamps),
        _text(row, "updatedAt", require_timestamps),
    )


class ListApplicationFeedbackOperation(
    _Query[models.ListApplicationFeedbackInput, models.ApplicationFeedbackPage]
):
    """List feedback submission identities for one application."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_APPLICATION_FEEDBACK_DEFINITION,
            "/applicationFeedback.list",
            models.ApplicationFeedbackPage,
            lambda input: {
                **_id_request("applicationId", input.application_id),
                **_page_request(input.cursor, input.limit),
            },
            lambda document: models.ApplicationFeedbackPage(*_page(document, _feedback)),
            "listed",
        )


class ListInterviewsOperation(_Query[models.ListInterviewsInput, models.InterviewPage]):
    """List Ashby interview identities and types."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_INTERVIEWS_DEFINITION,
            "/interview.list",
            models.InterviewPage,
            lambda input: _page_request(input.cursor, input.limit),
            lambda document: models.InterviewPage(*_page(document, _interview)),
            "listed",
        )


class GetInterviewOperation(_Query[models.GetInterviewInput, models.InterviewSummary]):
    """Read one Ashby interview identity."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_INTERVIEW_DEFINITION,
            "/interview.info",
            models.InterviewSummary,
            lambda input: _id_request("id", input.interview_id),
            lambda document: _interview(document.get("results")),
            "found",
        )


class ListInterviewSchedulesOperation(
    _Query[models.ListInterviewSchedulesInput, models.InterviewSchedulePage]
):
    """List interview schedules for an application."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_INTERVIEW_SCHEDULES_DEFINITION,
            "/interviewSchedule.list",
            models.InterviewSchedulePage,
            lambda input: {
                **_id_request("applicationId", input.application_id),
                **_page_request(input.cursor, input.limit),
            },
            lambda document: models.InterviewSchedulePage(*_page(document, _schedule)),
            "listed",
        )


class GetInterviewScheduleOperation(
    _Query[models.GetInterviewScheduleInput, models.InterviewScheduleSummary]
):
    """Read one Ashby interview schedule."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_INTERVIEW_SCHEDULE_DEFINITION,
            "/interviewSchedule.info",
            models.InterviewScheduleSummary,
            lambda input: _id_request("id", input.interview_schedule_id),
            lambda document: _schedule(document.get("results")),
            "found",
        )


class ListApplicationsOperation(_Query[models.ListApplicationsInput, models.ApplicationPage]):
    """List a bounded page of Ashby application identities."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_APPLICATIONS_DEFINITION,
            "/application.list",
            models.ApplicationPage,
            lambda input: _page_request(input.cursor, input.limit),
            lambda document: models.ApplicationPage(*_page(document, _application)),
            "listed",
        )


class GetApplicationOperation(_Query[models.GetApplicationInput, models.ApplicationSummary]):
    """Read one Ashby application identity and stage."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_APPLICATION_DEFINITION,
            "/application.info",
            models.ApplicationSummary,
            lambda input: _id_request("applicationId", input.application_id),
            lambda document: _application(document.get("results")),
            "found",
        )


class ListJobsOperation(_Query[models.ListJobsInput, models.JobPage]):
    """List a bounded page of Ashby job identities."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_JOBS_DEFINITION,
            "/job.list",
            models.JobPage,
            lambda input: _page_request(input.cursor, input.limit),
            lambda document: models.JobPage(*_page(document, _job)),
            "listed",
        )


class GetJobOperation(_Query[models.GetJobInput, models.JobSummary]):
    """Read one Ashby job identity and status."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_JOB_DEFINITION,
            "/job.info",
            models.JobSummary,
            lambda input: _id_request("id", input.job_id),
            lambda document: _job(document.get("results")),
            "found",
        )


class SearchJobsOperation(_Query[models.SearchJobsInput, models.JobSearchResults]):
    """Search Ashby jobs by title or requisition ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.SEARCH_JOBS_DEFINITION,
            "/job.search",
            models.JobSearchResults,
            _job_search_request,
            lambda document: models.JobSearchResults(_page(document, _job)[0]),
            "found",
        )


class ListCandidateNotesOperation(_Query[models.ListCandidateNotesInput, models.CandidateNotePage]):
    """List note identities for a candidate without exposing content or author details."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_CANDIDATE_NOTES_DEFINITION,
            "/candidate.listNotes",
            models.CandidateNotePage,
            lambda input: {
                **_id_request("candidateId", input.candidate_id),
                **_page_request(input.cursor, input.limit, default_limit=100),
            },
            lambda document: models.CandidateNotePage(*_page(document, _note)),
            "listed",
        )


class ListCandidateProjectsOperation(_Query[models.ListCandidateProjectsInput, models.CandidateProjectPage]):
    """List a bounded page of projects associated with one candidate."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_CANDIDATE_PROJECTS_DEFINITION,
            "/candidate.listProjects",
            models.CandidateProjectPage,
            lambda input: {
                **_id_request("candidateId", input.candidate_id),
                **_page_request(input.cursor, input.limit),
            },
            lambda document: models.CandidateProjectPage(*_page(document, _project)),
            "listed",
        )


class SearchCandidatesOperation(_Query[models.SearchCandidatesInput, models.CandidateSearchResults]):
    """Search candidate identities by name or email, omitting contact information from results."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.SEARCH_CANDIDATES_DEFINITION,
            "/candidate.search",
            models.CandidateSearchResults,
            _candidate_search_request,
            lambda document: models.CandidateSearchResults(
                _records(document, lambda raw: _candidate(raw, require_timestamps=True))
            ),
            "found",
        )


class ListCandidatesOperation(_Query[models.ListCandidatesInput, models.CandidatePage]):
    """List a bounded page of candidate identities without contact information."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_CANDIDATES_DEFINITION,
            "/candidate.list",
            models.CandidatePage,
            lambda input: _page_request(input.cursor, input.limit),
            lambda document: models.CandidatePage(*_page(document, _candidate), _text(document, "syncToken")),
            "listed",
        )
