# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Ashby writes whose requested effects are safe to repeat."""

from __future__ import annotations

import json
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

from ._generated import definitions, models
from .client import _valid_candidate_id
from .queries import _application, _candidate, _job, _object, _schedule, _text, _uuid

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_REFUSAL_STATUS = {400, 401, 403, 404, 411, 413, 414, 415, 422}


class _Mutation(Generic[_Input, _Output]):
    def __init__(
        self, client: Client, definition: MutationDefinition, empty: Callable[[], _Output], branch: str
    ) -> None:
        self._client = client
        self._definition = definition
        self._empty = empty
        self._branch = branch

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Use the stable Dex call identity without sending an unsupported provider key."""
        return IdempotencyKey(call_id)

    async def _write(
        self,
        call: Call,
        path: str,
        payload: dict[str, object],
        decode: Callable[[object], _Output],
        *,
        candidate: bool = False,
        not_found_branch: bool = False,
    ) -> MutationAttempt[_Output]:
        response = await self._client._post(call, path, payload)
        is_retry = call.context is not None and call.context.attempt > 1
        if response.error == "credential":
            if is_retry:
                return self._retry(FailureKind.TRANSPORT, "Earlier Ashby write remains unconfirmed")
            return self._terminal("defect", FailureKind.AUTHENTICATION, "Ashby credentials are unavailable")
        if response.error == "request":
            return self._retry(FailureKind.TRANSPORT, "Ashby write request failed")
        if response.status == 429:
            return self._retry(FailureKind.RATE_LIMIT, "Ashby rate limited the write", response.retry_after)
        if response.status == 408 or response.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "Ashby is temporarily unavailable", response.retry_after
            )
        if response.status != 200:
            if response.error or is_retry or not _http_refusal(response.status, response.body):
                return self._retry(
                    FailureKind.TRANSPORT,
                    "Ashby write outcome is unknown",
                    0 if candidate else response.retry_after,
                )
            return self._rejection(not_found_branch and response.status == 404)
        if response.error == "too_large":
            return self._retry(FailureKind.RESPONSE_TOO_LARGE, "Ashby write response exceeded its limit")
        if response.error:
            return self._retry(FailureKind.TRANSPORT, "Ashby write response was interrupted")
        try:
            document = _object(json.loads(response.body))
            if document.get("success") is False:
                if document.get("results") is not None:
                    _object(document["results"])
                code = _text(_object(document.get("errorInfo")), "code")
                if not (code.strip() if candidate else code):
                    raise ValueError("Ashby write error code is missing")
                if is_retry or not _business_refusal(document, code):
                    return self._retry(FailureKind.TRANSPORT, "Earlier Ashby write remains unconfirmed")
                return self._rejection(not_found_branch and code == "candidate_not_found")
            if document.get("success") is not True:
                raise ValueError("Ashby write confirmation is missing")
            value = decode(document.get("results"))
        except ValueError:
            return self._retry(FailureKind.PROTOCOL, "Ashby write result cannot be confirmed")
        return MutationAttempt.branch_result(self._branch, value, Receipt())

    def _rejection(self, not_found: bool) -> MutationAttempt[_Output]:
        if not_found:
            return self._terminal("notFound", FailureKind.NOT_FOUND, "Ashby did not find the candidate")
        return self._terminal("providerRejected", FailureKind.PROVIDER_REJECTION, "Ashby rejected the write")

    def _invalid(self) -> MutationAttempt[_Output]:
        return self._terminal("defect", FailureKind.VALIDATION, "Ashby write input is invalid")

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "ashby", self._definition.operation.operation_id, message)


def _field_empty(value: object, allow_empty_string: bool = False) -> bool:
    return value in (None, {}, []) or (allow_empty_string and value == "")


def _http_refusal(status: int, body: bytes) -> bool:
    if status not in _REFUSAL_STATUS:
        return False
    try:
        response = _object(json.loads(body))
    except ValueError:
        return False
    return (
        response.get("success") is not True
        and all(_field_empty(response.get(key)) for key in ("data", "result", "results"))
        and any(
            not _field_empty(response.get(key), True)
            for key in ("code", "message", "error", "errors", "errorInfo")
        )
    )


def _business_refusal(document: dict[str, object], code: str) -> bool:
    return bool(code.strip()) and all(_field_empty(document.get(key)) for key in ("data", "results"))


def _valid_ids(*values: str) -> bool:
    return all(_valid_candidate_id(value) for value in values)


def _confirmed(value: _Output, matches: Callable[[_Output], bool]) -> _Output:
    if not matches(value):
        raise ValueError("Ashby returned a different resource or outcome")
    return value


def _candidate_write(raw: object, candidate_id: str, name: str | None = None) -> models.CandidateProfile:
    profile = _candidate(raw, require_timestamps=True)
    if (
        profile.id.lower() != candidate_id.lower()
        or not profile.created_at.strip()
        or not profile.updated_at.strip()
        or (name is not None and profile.name != name)
    ):
        raise ValueError("Ashby did not confirm the candidate change")
    return profile


def _schedule_without_event(raw: object, event_id: str, schedule_id: str) -> models.InterviewScheduleSummary:
    events = _object(raw).get("interviewEvents")
    if not isinstance(events, list) or any(
        item is not None and _text(_object(item), "id") == event_id for item in events
    ):
        raise ValueError("Ashby did not confirm the event removal")
    return _confirmed(_schedule(raw), lambda value: value.id == schedule_id)


def _feedback_fields(fields: tuple[models.FeedbackFieldSubmission, ...]) -> list[dict[str, object]]:
    if not 1 <= len(fields) <= 100:
        raise ValueError("Ashby feedback field count is invalid")
    result: list[dict[str, object]] = []
    for field in fields:
        try:
            encoded = json.dumps(field.value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        except (TypeError, ValueError, RecursionError) as error:
            raise ValueError("Ashby feedback value is invalid") from error
        if not field.path.strip() or len(field.path.encode()) > 256 or len(encoded.encode()) > 8192:
            raise ValueError("Ashby feedback field is invalid")
        result.append({"path": field.path, "value": field.value})
    return result


def _feedback_submission(raw: object) -> models.FeedbackSubmissionReceipt:
    return models.FeedbackSubmissionReceipt(_uuid(_object(_object(raw).get("submittedFormInstance")), "id"))


def _deleted_application(raw: object) -> models.DeletedApplication:
    return models.DeletedApplication(_uuid(_object(raw), "applicationId"))


class SubmitApplicationFeedbackOperation(
    _Mutation[models.SubmitApplicationFeedbackInput, models.FeedbackSubmissionReceipt]
):
    """Submit or replace feedback for an interview event and user."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.SUBMIT_APPLICATION_FEEDBACK_DEFINITION,
            models.FeedbackSubmissionReceipt,
            "submitted",
        )

    async def invoke(
        self, call: Call, input: models.SubmitApplicationFeedbackInput
    ) -> MutationAttempt[models.FeedbackSubmissionReceipt]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(
            input.application_id, input.form_definition_id, input.user_id, input.interview_event_id
        ):
            return self._invalid()
        try:
            fields = _feedback_fields(input.field_submissions)
        except ValueError:
            return self._invalid()
        return await self._write(
            call,
            "/applicationFeedback.submit",
            {
                "applicationId": input.application_id,
                "formDefinitionId": input.form_definition_id,
                "userId": input.user_id,
                "interviewEventId": input.interview_event_id,
                "feedbackForm": {"fieldSubmissions": fields},
            },
            _feedback_submission,
        )


class CancelInterviewScheduleOperation(
    _Mutation[models.CancelInterviewScheduleInput, models.InterviewScheduleSummary]
):
    """Cancel an existing interview schedule."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.CANCEL_INTERVIEW_SCHEDULE_DEFINITION,
            models.InterviewScheduleSummary,
            "cancelled",
        )

    async def invoke(
        self, call: Call, input: models.CancelInterviewScheduleInput
    ) -> MutationAttempt[models.InterviewScheduleSummary]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(input.interview_schedule_id):
            return self._invalid()
        return await self._write(
            call,
            "/interviewSchedule.cancel",
            {"id": input.interview_schedule_id, "allowReschedule": False},
            lambda raw: _confirmed(
                _schedule(raw),
                lambda value: value.id == input.interview_schedule_id and value.status == "Cancelled",
            ),
        )


class CancelInterviewEventOperation(
    _Mutation[models.CancelInterviewEventInput, models.InterviewScheduleSummary]
):
    """Cancel one event on an API-created interview schedule."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.CANCEL_INTERVIEW_EVENT_DEFINITION,
            models.InterviewScheduleSummary,
            "cancelled",
        )

    async def invoke(
        self, call: Call, input: models.CancelInterviewEventInput
    ) -> MutationAttempt[models.InterviewScheduleSummary]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(input.interview_schedule_id, input.interview_event_id):
            return self._invalid()
        return await self._write(
            call,
            "/interviewSchedule.update",
            {
                "interviewScheduleId": input.interview_schedule_id,
                "interviewEventIdToCancel": input.interview_event_id,
                "allowFeedbackDeletion": False,
            },
            lambda raw: _schedule_without_event(raw, input.interview_event_id, input.interview_schedule_id),
        )


class TransferApplicationOperation(_Mutation[models.TransferApplicationInput, models.ApplicationSummary]):
    """Transfer an Ashby application to an absolute job and stage."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.TRANSFER_APPLICATION_DEFINITION, models.ApplicationSummary, "transferred"
        )

    async def invoke(
        self, call: Call, input: models.TransferApplicationInput
    ) -> MutationAttempt[models.ApplicationSummary]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(
            input.application_id, input.job_id, input.interview_plan_id, input.interview_stage_id
        ):
            return self._invalid()
        return await self._write(
            call,
            "/application.transfer",
            {
                "applicationId": input.application_id,
                "jobId": input.job_id,
                "interviewPlanId": input.interview_plan_id,
                "interviewStageId": input.interview_stage_id,
                "startAutomaticActivities": False,
            },
            lambda raw: _confirmed(
                _application(raw),
                lambda value: (
                    value.id == input.application_id
                    and value.job_id == input.job_id
                    and value.interview_stage_id == input.interview_stage_id
                ),
            ),
        )


class SetApplicationSourceOperation(_Mutation[models.SetApplicationSourceInput, models.ApplicationSummary]):
    """Replace an Ashby application's source."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.SET_APPLICATION_SOURCE_DEFINITION, models.ApplicationSummary, "set"
        )

    async def invoke(
        self, call: Call, input: models.SetApplicationSourceInput
    ) -> MutationAttempt[models.ApplicationSummary]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(input.application_id, input.source_id):
            return self._invalid()
        return await self._write(
            call,
            "/application.changeSource",
            {"applicationId": input.application_id, "sourceId": input.source_id},
            lambda raw: _confirmed(_application(raw), lambda value: value.id == input.application_id),
        )


class DeleteApplicationOperation(_Mutation[models.DeleteApplicationInput, models.DeletedApplication]):
    """Delete an Ashby application by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.DELETE_APPLICATION_DEFINITION, models.DeletedApplication, "deleted"
        )

    async def invoke(
        self, call: Call, input: models.DeleteApplicationInput
    ) -> MutationAttempt[models.DeletedApplication]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(input.application_id):
            return self._invalid()
        return await self._write(
            call,
            "/application.delete",
            {"applicationId": input.application_id},
            lambda raw: _confirmed(
                _deleted_application(raw), lambda value: value.application_id == input.application_id
            ),
        )


class UpdateJobTitleOperation(_Mutation[models.UpdateJobTitleInput, models.JobSummary]):
    """Replace an Ashby job title by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_JOB_TITLE_DEFINITION, models.JobSummary, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateJobTitleInput
    ) -> MutationAttempt[models.JobSummary]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(input.job_id) or not input.title.strip() or len(input.title.encode()) > 512:
            return self._invalid()
        return await self._write(
            call,
            "/job.update",
            {"jobId": input.job_id, "title": input.title},
            lambda raw: _confirmed(
                _job(raw),
                lambda value: value.id.lower() == input.job_id.lower() and value.title == input.title,
            ),
        )


class SetJobStatusOperation(_Mutation[models.SetJobStatusInput, models.JobSummary]):
    """Set an Ashby job status to Draft, Open, Closed, or Archived."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.SET_JOB_STATUS_DEFINITION, models.JobSummary, "set")

    async def invoke(self, call: Call, input: models.SetJobStatusInput) -> MutationAttempt[models.JobSummary]:
        """Validate inputs and send the Ashby write."""
        if (
            not _valid_ids(input.job_id)
            or input.status not in ("Draft", "Open", "Closed", "Archived")
            or (input.close_reason_id and (input.status != "Closed" or not _valid_ids(input.close_reason_id)))
        ):
            return self._invalid()
        payload: dict[str, object] = {"jobId": input.job_id, "status": input.status}
        if input.close_reason_id:
            payload["closeReasonId"] = input.close_reason_id
        return await self._write(
            call,
            "/job.setStatus",
            payload,
            lambda raw: _confirmed(
                _job(raw),
                lambda value: value.id.lower() == input.job_id.lower() and value.status == input.status,
            ),
        )


class AddCandidateProjectOperation(_Mutation[models.CandidateProjectInput, models.CandidateProfile]):
    """Add a candidate to an existing Ashby project."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.ADD_CANDIDATE_PROJECT_DEFINITION, models.CandidateProfile, "added"
        )

    async def invoke(
        self, call: Call, input: models.CandidateProjectInput
    ) -> MutationAttempt[models.CandidateProfile]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(input.candidate_id, input.project_id):
            return self._invalid()
        return await self._write(
            call,
            "/candidate.addProject",
            {"candidateId": input.candidate_id, "projectId": input.project_id},
            lambda raw: _candidate_write(raw, input.candidate_id),
            candidate=True,
        )


class RemoveCandidateProjectOperation(_Mutation[models.CandidateProjectInput, models.CandidateProfile]):
    """Remove a candidate from an Ashby project."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.REMOVE_CANDIDATE_PROJECT_DEFINITION, models.CandidateProfile, "removed"
        )

    async def invoke(
        self, call: Call, input: models.CandidateProjectInput
    ) -> MutationAttempt[models.CandidateProfile]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(input.candidate_id, input.project_id):
            return self._invalid()
        return await self._write(
            call,
            "/candidate.removeProject",
            {"candidateId": input.candidate_id, "projectId": input.project_id},
            lambda raw: _candidate_write(raw, input.candidate_id),
            candidate=True,
        )


class AddCandidateTagOperation(_Mutation[models.CandidateTagInput, models.CandidateProfile]):
    """Add an existing tag to a candidate."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.ADD_CANDIDATE_TAG_DEFINITION, models.CandidateProfile, "added")

    async def invoke(
        self, call: Call, input: models.CandidateTagInput
    ) -> MutationAttempt[models.CandidateProfile]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(input.candidate_id, input.tag_id):
            return self._invalid()
        return await self._write(
            call,
            "/candidate.addTag",
            {"candidateId": input.candidate_id, "tagId": input.tag_id},
            lambda raw: _candidate_write(raw, input.candidate_id),
            candidate=True,
        )


class RemoveCandidateTagOperation(_Mutation[models.CandidateTagInput, models.CandidateProfile]):
    """Remove an existing tag from a candidate."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.REMOVE_CANDIDATE_TAG_DEFINITION, models.CandidateProfile, "removed"
        )

    async def invoke(
        self, call: Call, input: models.CandidateTagInput
    ) -> MutationAttempt[models.CandidateProfile]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(input.candidate_id, input.tag_id):
            return self._invalid()
        return await self._write(
            call,
            "/candidate.removeTag",
            {"candidateId": input.candidate_id, "tagId": input.tag_id},
            lambda raw: _candidate_write(raw, input.candidate_id),
            candidate=True,
        )


class UpdateCandidateOperation(_Mutation[models.UpdateCandidateInput, models.CandidateProfile]):
    """Replace a candidate's display name by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_CANDIDATE_DEFINITION, models.CandidateProfile, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateCandidateInput
    ) -> MutationAttempt[models.CandidateProfile]:
        """Validate inputs and send the Ashby write."""
        if not _valid_ids(input.candidate_id) or not input.name.strip() or len(input.name.encode()) > 512:
            return self._invalid()
        return await self._write(
            call,
            "/candidate.update",
            {"candidateId": input.candidate_id, "name": input.name},
            lambda raw: _candidate_write(raw, input.candidate_id, input.name),
            candidate=True,
            not_found_branch=True,
        )
