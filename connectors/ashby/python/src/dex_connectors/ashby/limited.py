# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Ashby writes with persisted limits on possible sends."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import date, datetime
from typing import TYPE_CHECKING

from dex_connectors.sdk import Call, FailureKind, MutationAttempt, Receipt
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions, models
from .client import _Exchange
from .mutations import _business_refusal, _confirmed, _http_refusal, _Input, _Mutation, _Output, _valid_ids
from .queries import _application, _candidate, _job, _note, _object, _schedule, _text, _uuid, _valid_email

if TYPE_CHECKING:
    from .client import Client

_TIMESTAMP = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})"
    r"(?:[.,]([0-9]+))?(Z|([+-])([0-9]{2}):([0-9]{2}))"
)


class _LimitedWrite(_Mutation[_Input, _Output]):
    async def _send_limited(
        self,
        call: Call,
        path: str,
        payload: dict[str, object],
        decode: Callable[[object], _Output],
        *,
        application_write: bool = False,
        read_back_id: str = "",
    ) -> MutationAttempt[_Output]:
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return self._terminal("defect", FailureKind.LOCAL_DEFECT, "Ashby dispatch fence unavailable")
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.TRANSPORT, "Ashby dispatch checkpoint is unreadable")
        prior = decision.prior_send_upper_bound
        if prior and read_back_id:
            existing = await self._read_application(call, read_back_id, decode)
            if existing is not None:
                return MutationAttempt.branch_result(self._branch, existing, Receipt())
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return MutationAttempt.uncertain(
                self._empty(),
                self._failure(FailureKind.TRANSPORT, "Ashby write could not be confirmed"),
                Receipt(),
            )

        async def send(_: datetime) -> _Exchange:
            return await self._client._post(call, path, payload)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return self._retry(FailureKind.AVAILABILITY, "Ashby request was not dispatched")
        if response.error == "credential":
            if prior:
                kind = FailureKind.TRANSPORT if application_write else FailureKind.AUTHENTICATION
                return self._retry(kind, "Earlier Ashby write remains unconfirmed")
            return self._terminal("defect", FailureKind.AUTHENTICATION, "Ashby credentials are unavailable")
        if response.status in (429, 503):
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "Ashby resend checkpoint unavailable")
            kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
            return self._retry(kind, "Ashby temporarily rejected the write", response.retry_after)
        if response.error or response.status == 408 or response.status >= 500:
            return self._retry(FailureKind.TRANSPORT, "Ashby write outcome is unknown", response.retry_after)
        if response.status != 200:
            if not _http_refusal(response.status, response.body):
                return self._retry(FailureKind.TRANSPORT, "Ashby write outcome is unknown")
            return await self._refused(fence, bool(prior), application_write, record_resend=True)

        try:
            document = _object(json.loads(response.body))
            if document.get("success") is False:
                if document.get("results") is not None:
                    _object(document["results"])
                code = _text(_object(document.get("errorInfo")), "code", True)
                if not _business_refusal(document, code):
                    return self._retry(FailureKind.TRANSPORT, "Ashby response does not prove refusal")
                return await self._refused(
                    fence, bool(prior), application_write, record_resend=not application_write
                )
            if document.get("success") is not True:
                raise ValueError("Ashby confirmation missing")
            output = decode(document.get("results"))
        except ValueError:
            return self._retry(FailureKind.PROTOCOL, "Ashby write confirmation is invalid")
        return MutationAttempt.branch_result(self._branch, output, Receipt())

    async def _read_application(
        self, call: Call, application_id: str, decode: Callable[[object], _Output]
    ) -> _Output | None:
        response = await self._client._post(call, "/application.info", {"applicationId": application_id})
        if response.error or response.status != 200:
            return None
        try:
            document = _object(json.loads(response.body))
            return decode(document.get("results")) if document.get("success") is True else None
        except ValueError:
            return None

    async def _refused(
        self,
        fence: Fence,
        has_prior_send: bool,
        application_write: bool,
        *,
        record_resend: bool,
    ) -> MutationAttempt[_Output]:
        if has_prior_send:
            kind = FailureKind.TRANSPORT if application_write else FailureKind.PROVIDER_REJECTION
            return self._retry(kind, "Earlier Ashby write remains unconfirmed")
        if record_resend:
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.TRANSPORT, "Ashby refusal checkpoint unavailable")
        return self._terminal("providerRejected", FailureKind.PROVIDER_REJECTION, "Ashby rejected the write")


def _feedback_request(raw: object) -> models.FeedbackRequestReceipt:
    row = _object(raw)
    return models.FeedbackRequestReceipt(
        _uuid(row, "applicationId"),
        _uuid(row, "interviewEventId"),
        _uuid(row, "interviewerUserId"),
    )


def _interview_events(events: tuple[models.InterviewScheduleEvent, ...]) -> list[dict[str, object]]:
    if not 1 <= len(events) <= 10:
        raise ValueError("Ashby schedule event count is invalid")
    result: list[dict[str, object]] = []
    for event in events:
        start, end = _instant(event.start_time), _instant(event.end_time)
        if (
            start is None
            or end is None
            or start >= end
            or not 1 <= len(event.interviewers) <= 20
            or (event.interview_id and not _valid_ids(event.interview_id))
        ):
            raise ValueError("Ashby schedule event is invalid")
        interviewers: list[dict[str, object]] = []
        for interviewer in event.interviewers:
            if len(interviewer.email.encode()) > 254 or not _valid_email(interviewer.email):
                raise ValueError("Ashby interviewer email is invalid")
            entry: dict[str, object] = {"email": interviewer.email}
            if interviewer.feedback_required is not None:
                entry["feedbackRequired"] = interviewer.feedback_required
            interviewers.append(entry)
        request: dict[str, object] = {
            "startTime": event.start_time,
            "endTime": event.end_time,
            "interviewers": interviewers,
        }
        if event.interview_id:
            request["interviewId"] = event.interview_id
        result.append(request)
    return result


def _instant(value: str) -> tuple[int, int] | None:
    parts = _TIMESTAMP.fullmatch(value)
    if parts is None:
        return None
    year, month, day, hour, minute, second = (int(parts[index]) for index in range(1, 7))
    if hour > 23 or minute > 59 or second > 59:
        return None
    try:
        # Year zero follows the same calendar as year 400.
        ordinal = date(year or 400, month, day).toordinal() - (0 if year else 146097)
    except ValueError:
        return None
    offset = 0
    if parts[8] != "Z":
        offset_hours, offset_minutes = int(parts[10]), int(parts[11])
        if offset_hours > 24 or offset_minutes > 60:
            return None
        offset = (offset_hours * 60 + offset_minutes) * (-1 if parts[9] == "-" else 1)
    seconds = ((ordinal * 24 + hour) * 60 + minute - offset) * 60 + second
    return seconds, int((parts[7] or "").ljust(9, "0")[:9])


class RequestApplicationFeedbackOperation(
    _LimitedWrite[models.RequestApplicationFeedbackInput, models.FeedbackRequestReceipt]
):
    """Request feedback from an interviewer for one application."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.REQUEST_APPLICATION_FEEDBACK_DEFINITION,
            models.FeedbackRequestReceipt,
            "requested",
        )

    async def invoke(
        self, call: Call, input: models.RequestApplicationFeedbackInput
    ) -> MutationAttempt[models.FeedbackRequestReceipt]:
        """Validate inputs and send the bounded Ashby write."""
        if not _valid_ids(input.application_id, input.interview_id, input.interviewer_user_id):
            return self._invalid()
        return await self._send_limited(
            call,
            "/applicationFeedbackRequest.create",
            {
                "applicationId": input.application_id,
                "interviewId": input.interview_id,
                "interviewerUserId": input.interviewer_user_id,
            },
            lambda raw: _confirmed(
                _feedback_request(raw),
                lambda value: (
                    value.application_id == input.application_id
                    and value.interviewer_user_id == input.interviewer_user_id
                ),
            ),
        )


class CreateInterviewScheduleOperation(
    _LimitedWrite[models.CreateInterviewScheduleInput, models.InterviewScheduleSummary]
):
    """Create a scheduled interview event for an application."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.CREATE_INTERVIEW_SCHEDULE_DEFINITION,
            models.InterviewScheduleSummary,
            "created",
        )

    async def invoke(
        self, call: Call, input: models.CreateInterviewScheduleInput
    ) -> MutationAttempt[models.InterviewScheduleSummary]:
        """Validate inputs and send the bounded Ashby write."""
        if not _valid_ids(input.application_id):
            return self._invalid()
        try:
            events = _interview_events(input.interview_events)
        except ValueError:
            return self._invalid()
        return await self._send_limited(
            call,
            "/interviewSchedule.create",
            {"applicationId": input.application_id, "interviewEvents": events},
            lambda raw: _confirmed(
                _schedule(raw), lambda value: value.application_id == input.application_id
            ),
        )


class CreateApplicationOperation(_LimitedWrite[models.CreateApplicationInput, models.ApplicationSummary]):
    """Consider an existing candidate for an Ashby job."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.CREATE_APPLICATION_DEFINITION, models.ApplicationSummary, "created"
        )

    async def invoke(
        self, call: Call, input: models.CreateApplicationInput
    ) -> MutationAttempt[models.ApplicationSummary]:
        """Validate inputs and send the bounded Ashby write."""
        if not _valid_ids(input.candidate_id, input.job_id):
            return self._invalid()
        return await self._send_limited(
            call,
            "/application.create",
            {"candidateId": input.candidate_id, "jobId": input.job_id},
            lambda raw: _confirmed(
                _application(raw),
                lambda value: value.candidate_id == input.candidate_id and value.job_id == input.job_id,
            ),
            application_write=True,
        )


class ChangeApplicationStageOperation(
    _LimitedWrite[models.ChangeApplicationStageInput, models.ApplicationSummary]
):
    """Move an Ashby application to an absolute interview stage."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.CHANGE_APPLICATION_STAGE_DEFINITION, models.ApplicationSummary, "changed"
        )

    async def invoke(
        self, call: Call, input: models.ChangeApplicationStageInput
    ) -> MutationAttempt[models.ApplicationSummary]:
        """Validate inputs and send the bounded Ashby write."""
        if not _valid_ids(input.application_id, input.interview_stage_id) or (
            input.archive_reason_id and not _valid_ids(input.archive_reason_id)
        ):
            return self._invalid()
        return await self._send_limited(
            call,
            "/application.changeStage",
            {
                "applicationId": input.application_id,
                "interviewStageId": input.interview_stage_id,
                **({"archiveReasonId": input.archive_reason_id} if input.archive_reason_id else {}),
            },
            lambda raw: _confirmed(
                _application(raw),
                lambda value: (
                    value.id == input.application_id and value.interview_stage_id == input.interview_stage_id
                ),
            ),
            application_write=True,
            read_back_id=input.application_id,
        )


class CreateJobOperation(_LimitedWrite[models.CreateJobInput, models.JobSummary]):
    """Create an Ashby job with a title, team, and location."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_JOB_DEFINITION, models.JobSummary, "created")

    async def invoke(self, call: Call, input: models.CreateJobInput) -> MutationAttempt[models.JobSummary]:
        """Validate inputs and send the bounded Ashby write."""
        if (
            not _valid_ids(input.team_id, input.location_id)
            or not input.title.strip()
            or len(input.title.encode()) > 512
        ):
            return self._invalid()
        return await self._send_limited(
            call,
            "/job.create",
            {"teamId": input.team_id, "locationId": input.location_id, "title": input.title},
            lambda raw: _confirmed(_job(raw), lambda value: value.title == input.title),
        )


class CreateCandidateNoteOperation(
    _LimitedWrite[models.CreateCandidateNoteInput, models.CandidateNoteSummary]
):
    """Create a plaintext note on a candidate, omitting its content from the result."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.CREATE_CANDIDATE_NOTE_DEFINITION, models.CandidateNoteSummary, "created"
        )

    async def invoke(
        self, call: Call, input: models.CreateCandidateNoteInput
    ) -> MutationAttempt[models.CandidateNoteSummary]:
        """Validate inputs and send the bounded Ashby write."""
        if not _valid_ids(input.candidate_id) or not input.note.strip() or len(input.note.encode()) > 8192:
            return self._invalid()
        return await self._send_limited(
            call,
            "/candidate.createNote",
            {"candidateId": input.candidate_id, "note": input.note},
            _note,
        )


class CreateCandidateOperation(_LimitedWrite[models.CreateCandidateInput, models.CandidateProfile]):
    """Create a candidate with a display name; a duplicate after an ambiguous send may be acceptable."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_CANDIDATE_DEFINITION, models.CandidateProfile, "created")

    async def invoke(
        self, call: Call, input: models.CreateCandidateInput
    ) -> MutationAttempt[models.CandidateProfile]:
        """Validate inputs and send the bounded Ashby write."""
        if not input.name.strip() or len(input.name.encode()) > 512:
            return self._invalid()
        return await self._send_limited(
            call,
            "/candidate.create",
            {"name": input.name},
            lambda raw: _confirmed(
                _candidate(raw, require_timestamps=True), lambda value: value.name == input.name
            ),
        )
