# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Ashby metadata Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.ashby import (
    ApplicationFeedbackPage,
    ApplicationPage,
    ApplicationSummary,
    CandidateNotePage,
    CandidatePage,
    CandidateProjectPage,
    CandidateSearchResults,
    Connection,
    GetApplicationInput,
    GetInterviewInput,
    GetInterviewScheduleInput,
    GetJobInput,
    InterviewPage,
    InterviewSchedulePage,
    InterviewScheduleSummary,
    InterviewSummary,
    JobPage,
    JobSearchResults,
    JobSummary,
    ListApplicationFeedbackInput,
    ListApplicationsInput,
    ListCandidateNotesInput,
    ListCandidateProjectsInput,
    ListCandidatesInput,
    ListInterviewSchedulesInput,
    ListInterviewsInput,
    ListJobsInput,
    SearchCandidatesInput,
    SearchJobsInput,
    new_get_application_step,
    new_get_interview_schedule_step,
    new_get_interview_step,
    new_get_job_step,
    new_list_application_feedback_step,
    new_list_applications_step,
    new_list_candidate_notes_step,
    new_list_candidate_projects_step,
    new_list_candidates_step,
    new_list_interview_schedules_step,
    new_list_interviews_step,
    new_list_jobs_step,
    new_search_candidates_step,
    new_search_jobs_step,
)

CONNECTION_NAME = "ashby"


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _ListApplicationFeedbackCompleted(dex.Step[QueryResult[ApplicationFeedbackPage]]):
    def get_step_type(self) -> str:
        return "AshbyListApplicationFeedbackCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ApplicationFeedbackPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListApplicationFeedbackFlow(dex.Flow[ListApplicationFeedbackInput]):
    """List feedback submission identities for one application."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListApplicationFeedbackCompleted()
        self._operation = new_list_application_feedback_step(
            step_type="AshbyListApplicationFeedback",
            step_input_type=ListApplicationFeedbackInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "List feedback submission identities for one application.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyListApplicationFeedbackPython"

    def get_steps(self) -> dex.StepList[ListApplicationFeedbackInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _ListInterviewsCompleted(dex.Step[QueryResult[InterviewPage]]):
    def get_step_type(self) -> str:
        return "AshbyListInterviewsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InterviewPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInterviewsFlow(dex.Flow[ListInterviewsInput]):
    """List Ashby interview identities and types."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListInterviewsCompleted()
        self._operation = new_list_interviews_step(
            step_type="AshbyListInterviews",
            step_input_type=ListInterviewsInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "List Ashby interview identities and types.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyListInterviewsPython"

    def get_steps(self) -> dex.StepList[ListInterviewsInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _GetInterviewCompleted(dex.Step[QueryResult[InterviewSummary]]):
    def get_step_type(self) -> str:
        return "AshbyGetInterviewCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InterviewSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInterviewFlow(dex.Flow[GetInterviewInput]):
    """Read one Ashby interview identity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetInterviewCompleted()
        self._operation = new_get_interview_step(
            step_type="AshbyGetInterview",
            step_input_type=GetInterviewInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Read one Ashby interview identity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyGetInterviewPython"

    def get_steps(self) -> dex.StepList[GetInterviewInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _ListInterviewSchedulesCompleted(dex.Step[QueryResult[InterviewSchedulePage]]):
    def get_step_type(self) -> str:
        return "AshbyListInterviewSchedulesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InterviewSchedulePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInterviewSchedulesFlow(dex.Flow[ListInterviewSchedulesInput]):
    """List interview schedules for an application."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListInterviewSchedulesCompleted()
        self._operation = new_list_interview_schedules_step(
            step_type="AshbyListInterviewSchedules",
            step_input_type=ListInterviewSchedulesInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "List interview schedules for an application.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyListInterviewSchedulesPython"

    def get_steps(self) -> dex.StepList[ListInterviewSchedulesInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _GetInterviewScheduleCompleted(dex.Step[QueryResult[InterviewScheduleSummary]]):
    def get_step_type(self) -> str:
        return "AshbyGetInterviewScheduleCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InterviewScheduleSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInterviewScheduleFlow(dex.Flow[GetInterviewScheduleInput]):
    """Read one Ashby interview schedule."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetInterviewScheduleCompleted()
        self._operation = new_get_interview_schedule_step(
            step_type="AshbyGetInterviewSchedule",
            step_input_type=GetInterviewScheduleInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Read one Ashby interview schedule.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyGetInterviewSchedulePython"

    def get_steps(self) -> dex.StepList[GetInterviewScheduleInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _ListApplicationsCompleted(dex.Step[QueryResult[ApplicationPage]]):
    def get_step_type(self) -> str:
        return "AshbyListApplicationsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ApplicationPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListApplicationsFlow(dex.Flow[ListApplicationsInput]):
    """List a bounded page of Ashby application identities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListApplicationsCompleted()
        self._operation = new_list_applications_step(
            step_type="AshbyListApplications",
            step_input_type=ListApplicationsInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "List a bounded page of Ashby application identities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyListApplicationsPython"

    def get_steps(self) -> dex.StepList[ListApplicationsInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _GetApplicationCompleted(dex.Step[QueryResult[ApplicationSummary]]):
    def get_step_type(self) -> str:
        return "AshbyGetApplicationCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ApplicationSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetApplicationFlow(dex.Flow[GetApplicationInput]):
    """Read one Ashby application identity and stage."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetApplicationCompleted()
        self._operation = new_get_application_step(
            step_type="AshbyGetApplication",
            step_input_type=GetApplicationInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Read one Ashby application identity and stage.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyGetApplicationPython"

    def get_steps(self) -> dex.StepList[GetApplicationInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _ListJobsCompleted(dex.Step[QueryResult[JobPage]]):
    def get_step_type(self) -> str:
        return "AshbyListJobsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[JobPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListJobsFlow(dex.Flow[ListJobsInput]):
    """List a bounded page of Ashby job identities."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListJobsCompleted()
        self._operation = new_list_jobs_step(
            step_type="AshbyListJobs",
            step_input_type=ListJobsInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "List a bounded page of Ashby job identities.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyListJobsPython"

    def get_steps(self) -> dex.StepList[ListJobsInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _GetJobCompleted(dex.Step[QueryResult[JobSummary]]):
    def get_step_type(self) -> str:
        return "AshbyGetJobCompleted"

    def execute(self, context: dex.Context, input: QueryResult[JobSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetJobFlow(dex.Flow[GetJobInput]):
    """Read one Ashby job identity and status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetJobCompleted()
        self._operation = new_get_job_step(
            step_type="AshbyGetJob",
            step_input_type=GetJobInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Read one Ashby job identity and status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyGetJobPython"

    def get_steps(self) -> dex.StepList[GetJobInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _SearchJobsCompleted(dex.Step[QueryResult[JobSearchResults]]):
    def get_step_type(self) -> str:
        return "AshbySearchJobsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[JobSearchResults]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchJobsFlow(dex.Flow[SearchJobsInput]):
    """Search Ashby jobs by title or requisition ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchJobsCompleted()
        self._operation = new_search_jobs_step(
            step_type="AshbySearchJobs",
            step_input_type=SearchJobsInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Search Ashby jobs by title or requisition ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbySearchJobsPython"

    def get_steps(self) -> dex.StepList[SearchJobsInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _ListCandidateNotesCompleted(dex.Step[QueryResult[CandidateNotePage]]):
    def get_step_type(self) -> str:
        return "AshbyListCandidateNotesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CandidateNotePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCandidateNotesFlow(dex.Flow[ListCandidateNotesInput]):
    """List note identities for a candidate without exposing content or author details."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCandidateNotesCompleted()
        self._operation = new_list_candidate_notes_step(
            step_type="AshbyListCandidateNotes",
            step_input_type=ListCandidateNotesInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "List note identities, timestamps, and privacy flags.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyListCandidateNotesPython"

    def get_steps(self) -> dex.StepList[ListCandidateNotesInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _ListCandidateProjectsCompleted(dex.Step[QueryResult[CandidateProjectPage]]):
    def get_step_type(self) -> str:
        return "AshbyListCandidateProjectsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CandidateProjectPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCandidateProjectsFlow(dex.Flow[ListCandidateProjectsInput]):
    """List a bounded page of projects associated with one candidate."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCandidateProjectsCompleted()
        self._operation = new_list_candidate_projects_step(
            step_type="AshbyListCandidateProjects",
            step_input_type=ListCandidateProjectsInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "List a bounded page of projects associated with one candidate.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyListCandidateProjectsPython"

    def get_steps(self) -> dex.StepList[ListCandidateProjectsInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _SearchCandidatesCompleted(dex.Step[QueryResult[CandidateSearchResults]]):
    def get_step_type(self) -> str:
        return "AshbySearchCandidatesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CandidateSearchResults]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchCandidatesFlow(dex.Flow[SearchCandidatesInput]):
    """Search candidate identities by name or email, omitting contact information from results."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchCandidatesCompleted()
        self._operation = new_search_candidates_step(
            step_type="AshbySearchCandidates",
            step_input_type=SearchCandidatesInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "Find candidate identities by name or email.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbySearchCandidatesPython"

    def get_steps(self) -> dex.StepList[SearchCandidatesInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:ashby group-label:"Ashby"
# dex:explanation text:"Return the successful result."
class _ListCandidatesCompleted(dex.Step[QueryResult[CandidatePage]]):
    def get_step_type(self) -> str:
        return "AshbyListCandidatesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CandidatePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCandidatesFlow(dex.Flow[ListCandidatesInput]):
    """List a bounded page of candidate identities without contact information."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCandidatesCompleted()
        self._operation = new_list_candidates_step(
            step_type="AshbyListCandidates",
            step_input_type=ListCandidatesInput,
            annotations={
                "groupId": "ashby",
                "groupLabel": "Ashby",
                "explanation": "List a bounded page of candidate identities without contact information.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "AshbyListCandidatesPython"

    def get_steps(self) -> dex.StepList[ListCandidatesInput]:
        """Register the Ashby operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
