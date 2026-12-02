# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Ashby metadata Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.ashby import (
    ApplicationSummary,
    CancelInterviewEventInput,
    CancelInterviewScheduleInput,
    CandidateProfile,
    CandidateProjectInput,
    CandidateTagInput,
    Connection,
    DeleteApplicationInput,
    DeletedApplication,
    FeedbackSubmissionReceipt,
    InterviewScheduleSummary,
    JobSummary,
    SetApplicationSourceInput,
    SetJobStatusInput,
    SubmitApplicationFeedbackInput,
    TransferApplicationInput,
    UpdateCandidateInput,
    UpdateJobTitleInput,
    new_add_candidate_project_step,
    new_add_candidate_tag_step,
    new_cancel_interview_event_step,
    new_cancel_interview_schedule_step,
    new_delete_application_step,
    new_remove_candidate_project_step,
    new_remove_candidate_tag_step,
    new_set_application_source_step,
    new_set_job_status_step,
    new_submit_application_feedback_step,
    new_transfer_application_step,
    new_update_candidate_step,
    new_update_job_title_step,
)

CONNECTION_NAME = "ashby"


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _SubmitApplicationFeedbackCompleted(dex.Step[MutationResult[FeedbackSubmissionReceipt]]):
    def get_step_type(self) -> str:
        return "AshbySubmitApplicationFeedbackCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[FeedbackSubmissionReceipt]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SubmitApplicationFeedbackFlow(dex.Flow[SubmitApplicationFeedbackInput]):
    """Submit or replace feedback for an interview event and user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SubmitApplicationFeedbackCompleted()
        self._operation = new_submit_application_feedback_step(
            step_type="AshbySubmitApplicationFeedback",
            step_input_type=SubmitApplicationFeedbackInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Submit or replace feedback for an interview event and user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            submitted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbySubmitApplicationFeedbackPython"

    def get_steps(self) -> dex.StepList[SubmitApplicationFeedbackInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _CancelInterviewScheduleCompleted(dex.Step[MutationResult[InterviewScheduleSummary]]):
    def get_step_type(self) -> str:
        return "AshbyCancelInterviewScheduleCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[InterviewScheduleSummary]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelInterviewScheduleFlow(dex.Flow[CancelInterviewScheduleInput]):
    """Cancel an existing interview schedule."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelInterviewScheduleCompleted()
        self._operation = new_cancel_interview_schedule_step(
            step_type="AshbyCancelInterviewSchedule",
            step_input_type=CancelInterviewScheduleInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Cancel an existing interview schedule.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            cancelled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyCancelInterviewSchedulePython"

    def get_steps(self) -> dex.StepList[CancelInterviewScheduleInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _CancelInterviewEventCompleted(dex.Step[MutationResult[InterviewScheduleSummary]]):
    def get_step_type(self) -> str:
        return "AshbyCancelInterviewEventCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[InterviewScheduleSummary]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelInterviewEventFlow(dex.Flow[CancelInterviewEventInput]):
    """Cancel one event on an API-created interview schedule."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelInterviewEventCompleted()
        self._operation = new_cancel_interview_event_step(
            step_type="AshbyCancelInterviewEvent",
            step_input_type=CancelInterviewEventInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Cancel one event on an API-created interview schedule.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            cancelled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyCancelInterviewEventPython"

    def get_steps(self) -> dex.StepList[CancelInterviewEventInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _TransferApplicationCompleted(dex.Step[MutationResult[ApplicationSummary]]):
    def get_step_type(self) -> str:
        return "AshbyTransferApplicationCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ApplicationSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class TransferApplicationFlow(dex.Flow[TransferApplicationInput]):
    """Transfer an Ashby application to an absolute job and stage."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _TransferApplicationCompleted()
        self._operation = new_transfer_application_step(
            step_type="AshbyTransferApplication",
            step_input_type=TransferApplicationInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Transfer an Ashby application to an absolute job and stage.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            transferred=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyTransferApplicationPython"

    def get_steps(self) -> dex.StepList[TransferApplicationInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _SetApplicationSourceCompleted(dex.Step[MutationResult[ApplicationSummary]]):
    def get_step_type(self) -> str:
        return "AshbySetApplicationSourceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ApplicationSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetApplicationSourceFlow(dex.Flow[SetApplicationSourceInput]):
    """Replace an Ashby application's source."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetApplicationSourceCompleted()
        self._operation = new_set_application_source_step(
            step_type="AshbySetApplicationSource",
            step_input_type=SetApplicationSourceInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Replace an Ashby application's source.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            set=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbySetApplicationSourcePython"

    def get_steps(self) -> dex.StepList[SetApplicationSourceInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _DeleteApplicationCompleted(dex.Step[MutationResult[DeletedApplication]]):
    def get_step_type(self) -> str:
        return "AshbyDeleteApplicationCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedApplication]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteApplicationFlow(dex.Flow[DeleteApplicationInput]):
    """Delete an Ashby application by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteApplicationCompleted()
        self._operation = new_delete_application_step(
            step_type="AshbyDeleteApplication",
            step_input_type=DeleteApplicationInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Delete an Ashby application by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyDeleteApplicationPython"

    def get_steps(self) -> dex.StepList[DeleteApplicationInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _UpdateJobTitleCompleted(dex.Step[MutationResult[JobSummary]]):
    def get_step_type(self) -> str:
        return "AshbyUpdateJobTitleCompleted"

    def execute(self, context: dex.Context, input: MutationResult[JobSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateJobTitleFlow(dex.Flow[UpdateJobTitleInput]):
    """Replace an Ashby job title by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateJobTitleCompleted()
        self._operation = new_update_job_title_step(
            step_type="AshbyUpdateJobTitle",
            step_input_type=UpdateJobTitleInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Replace an Ashby job title by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyUpdateJobTitlePython"

    def get_steps(self) -> dex.StepList[UpdateJobTitleInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _SetJobStatusCompleted(dex.Step[MutationResult[JobSummary]]):
    def get_step_type(self) -> str:
        return "AshbySetJobStatusCompleted"

    def execute(self, context: dex.Context, input: MutationResult[JobSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetJobStatusFlow(dex.Flow[SetJobStatusInput]):
    """Set an Ashby job status to Draft, Open, Closed, or Archived."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetJobStatusCompleted()
        self._operation = new_set_job_status_step(
            step_type="AshbySetJobStatus",
            step_input_type=SetJobStatusInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Set an Ashby job status to Draft, Open, Closed, or Archived.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            set=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbySetJobStatusPython"

    def get_steps(self) -> dex.StepList[SetJobStatusInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _AddCandidateProjectCompleted(dex.Step[MutationResult[CandidateProfile]]):
    def get_step_type(self) -> str:
        return "AshbyAddCandidateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CandidateProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddCandidateProjectFlow(dex.Flow[CandidateProjectInput]):
    """Add a candidate to an existing Ashby project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AddCandidateProjectCompleted()
        self._operation = new_add_candidate_project_step(
            step_type="AshbyAddCandidateProject",
            step_input_type=CandidateProjectInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Add a candidate to an existing Ashby project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            added=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyAddCandidateProjectPython"

    def get_steps(self) -> dex.StepList[CandidateProjectInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _RemoveCandidateProjectCompleted(dex.Step[MutationResult[CandidateProfile]]):
    def get_step_type(self) -> str:
        return "AshbyRemoveCandidateProjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CandidateProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveCandidateProjectFlow(dex.Flow[CandidateProjectInput]):
    """Remove a candidate from an Ashby project."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RemoveCandidateProjectCompleted()
        self._operation = new_remove_candidate_project_step(
            step_type="AshbyRemoveCandidateProject",
            step_input_type=CandidateProjectInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Remove a candidate from an Ashby project.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            removed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyRemoveCandidateProjectPython"

    def get_steps(self) -> dex.StepList[CandidateProjectInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _AddCandidateTagCompleted(dex.Step[MutationResult[CandidateProfile]]):
    def get_step_type(self) -> str:
        return "AshbyAddCandidateTagCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CandidateProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddCandidateTagFlow(dex.Flow[CandidateTagInput]):
    """Add an existing tag to a candidate."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AddCandidateTagCompleted()
        self._operation = new_add_candidate_tag_step(
            step_type="AshbyAddCandidateTag",
            step_input_type=CandidateTagInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Add an existing tag to a candidate.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            added=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyAddCandidateTagPython"

    def get_steps(self) -> dex.StepList[CandidateTagInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _RemoveCandidateTagCompleted(dex.Step[MutationResult[CandidateProfile]]):
    def get_step_type(self) -> str:
        return "AshbyRemoveCandidateTagCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CandidateProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveCandidateTagFlow(dex.Flow[CandidateTagInput]):
    """Remove an existing tag from a candidate."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RemoveCandidateTagCompleted()
        self._operation = new_remove_candidate_tag_step(
            step_type="AshbyRemoveCandidateTag",
            step_input_type=CandidateTagInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Remove an existing tag from a candidate.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            removed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyRemoveCandidateTagPython"

    def get_steps(self) -> dex.StepList[CandidateTagInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _UpdateCandidateCompleted(dex.Step[MutationResult[CandidateProfile]]):
    def get_step_type(self) -> str:
        return "AshbyUpdateCandidateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CandidateProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCandidateFlow(dex.Flow[UpdateCandidateInput]):
    """Replace a candidate's display name by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCandidateCompleted()
        self._operation = new_update_candidate_step(
            step_type="AshbyUpdateCandidate",
            step_input_type=UpdateCandidateInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Replace a candidate's display name by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyUpdateCandidatePython"

    def get_steps(self) -> dex.StepList[UpdateCandidateInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
