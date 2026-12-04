# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Ashby metadata Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.ashby import (
    ApplicationSummary,
    CandidateNoteSummary,
    CandidateProfile,
    ChangeApplicationStageInput,
    Connection,
    CreateApplicationInput,
    CreateCandidateInput,
    CreateCandidateNoteInput,
    CreateInterviewScheduleInput,
    CreateJobInput,
    FeedbackRequestReceipt,
    InterviewScheduleSummary,
    JobSummary,
    RequestApplicationFeedbackInput,
    new_change_application_stage_step,
    new_create_application_step,
    new_create_candidate_note_step,
    new_create_candidate_step,
    new_create_interview_schedule_step,
    new_create_job_step,
    new_request_application_feedback_step,
)

CONNECTION_NAME = "ashby"


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _RequestApplicationFeedbackCompleted(dex.Step[MutationResult[FeedbackRequestReceipt]]):
    def get_step_type(self) -> str:
        return "AshbyRequestApplicationFeedbackCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[FeedbackRequestReceipt]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RequestApplicationFeedbackFlow(dex.Flow[RequestApplicationFeedbackInput]):
    """Request feedback from an interviewer for one application."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RequestApplicationFeedbackCompleted()
        self._operation = new_request_application_feedback_step(
            step_type="AshbyRequestApplicationFeedback",
            step_input_type=RequestApplicationFeedbackInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Request feedback from an interviewer for one application.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            requested=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyRequestApplicationFeedbackPython"

    def get_steps(self) -> dex.StepList[RequestApplicationFeedbackInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _CreateInterviewScheduleCompleted(dex.Step[MutationResult[InterviewScheduleSummary]]):
    def get_step_type(self) -> str:
        return "AshbyCreateInterviewScheduleCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[InterviewScheduleSummary]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateInterviewScheduleFlow(dex.Flow[CreateInterviewScheduleInput]):
    """Create a scheduled interview event for an application."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateInterviewScheduleCompleted()
        self._operation = new_create_interview_schedule_step(
            step_type="AshbyCreateInterviewSchedule",
            step_input_type=CreateInterviewScheduleInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Create a scheduled interview event for an application.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyCreateInterviewSchedulePython"

    def get_steps(self) -> dex.StepList[CreateInterviewScheduleInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _CreateApplicationCompleted(dex.Step[MutationResult[ApplicationSummary]]):
    def get_step_type(self) -> str:
        return "AshbyCreateApplicationCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ApplicationSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateApplicationFlow(dex.Flow[CreateApplicationInput]):
    """Consider an existing candidate for an Ashby job."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateApplicationCompleted()
        self._operation = new_create_application_step(
            step_type="AshbyCreateApplication",
            step_input_type=CreateApplicationInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Consider an existing candidate for an Ashby job.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyCreateApplicationPython"

    def get_steps(self) -> dex.StepList[CreateApplicationInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _ChangeApplicationStageCompleted(dex.Step[MutationResult[ApplicationSummary]]):
    def get_step_type(self) -> str:
        return "AshbyChangeApplicationStageCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ApplicationSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ChangeApplicationStageFlow(dex.Flow[ChangeApplicationStageInput]):
    """Move an Ashby application to an absolute interview stage."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ChangeApplicationStageCompleted()
        self._operation = new_change_application_stage_step(
            step_type="AshbyChangeApplicationStage",
            step_input_type=ChangeApplicationStageInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Move an Ashby application to an absolute interview stage.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            changed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyChangeApplicationStagePython"

    def get_steps(self) -> dex.StepList[ChangeApplicationStageInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _CreateJobCompleted(dex.Step[MutationResult[JobSummary]]):
    def get_step_type(self) -> str:
        return "AshbyCreateJobCompleted"

    def execute(self, context: dex.Context, input: MutationResult[JobSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateJobFlow(dex.Flow[CreateJobInput]):
    """Create an Ashby job with a title, team, and location."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateJobCompleted()
        self._operation = new_create_job_step(
            step_type="AshbyCreateJob",
            step_input_type=CreateJobInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Create an Ashby job with a title, team, and location.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyCreateJobPython"

    def get_steps(self) -> dex.StepList[CreateJobInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _CreateCandidateNoteCompleted(dex.Step[MutationResult[CandidateNoteSummary]]):
    def get_step_type(self) -> str:
        return "AshbyCreateCandidateNoteCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CandidateNoteSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCandidateNoteFlow(dex.Flow[CreateCandidateNoteInput]):
    """Create a plaintext note on a candidate, omitting its content from the result."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCandidateNoteCompleted()
        self._operation = new_create_candidate_note_step(
            step_type="AshbyCreateCandidateNote",
            step_input_type=CreateCandidateNoteInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Create a candidate note and return its identity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyCreateCandidateNotePython"

    def get_steps(self) -> dex.StepList[CreateCandidateNoteInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _CreateCandidateCompleted(dex.Step[MutationResult[CandidateProfile]]):
    def get_step_type(self) -> str:
        return "AshbyCreateCandidateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CandidateProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCandidateFlow(dex.Flow[CreateCandidateInput]):
    """Create a candidate with a display name; a duplicate after an ambiguous send may be acceptable."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCandidateCompleted()
        self._operation = new_create_candidate_step(
            step_type="AshbyCreateCandidate",
            step_input_type=CreateCandidateInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Create an Ashby candidate with the supplied display name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyCreateCandidatePython"

    def get_steps(self) -> dex.StepList[CreateCandidateInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
