# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "ashby"
PROVIDER = "ashby"
LIST_APPLICATION_FEEDBACK_OPERATION_ID = "listApplicationFeedback"
LIST_INTERVIEWS_OPERATION_ID = "listInterviews"
GET_INTERVIEW_OPERATION_ID = "getInterview"
LIST_INTERVIEW_SCHEDULES_OPERATION_ID = "listInterviewSchedules"
GET_INTERVIEW_SCHEDULE_OPERATION_ID = "getInterviewSchedule"
LIST_APPLICATIONS_OPERATION_ID = "listApplications"
GET_APPLICATION_OPERATION_ID = "getApplication"
LIST_JOBS_OPERATION_ID = "listJobs"
GET_JOB_OPERATION_ID = "getJob"
SEARCH_JOBS_OPERATION_ID = "searchJobs"
LIST_CANDIDATE_NOTES_OPERATION_ID = "listCandidateNotes"
LIST_CANDIDATE_PROJECTS_OPERATION_ID = "listCandidateProjects"
SEARCH_CANDIDATES_OPERATION_ID = "searchCandidates"
LIST_CANDIDATES_OPERATION_ID = "listCandidates"
GET_CANDIDATE_OPERATION_ID = "getCandidate"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

LIST_APPLICATION_FEEDBACK_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_APPLICATION_FEEDBACK_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Ashby returned the feedback result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the feedback request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local feedback input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INTERVIEWS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INTERVIEWS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Ashby returned the interview result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the interview request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local interview input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INTERVIEW_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INTERVIEW_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Ashby returned the interview result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the interview request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local interview input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INTERVIEW_SCHEDULES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INTERVIEW_SCHEDULES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Ashby returned the interview result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the interview request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local interview input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INTERVIEW_SCHEDULE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INTERVIEW_SCHEDULE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Ashby returned the interview result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the interview request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local interview input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_APPLICATIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_APPLICATIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Ashby returned the application result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the application request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local application input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_APPLICATION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_APPLICATION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Ashby returned the application result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the application request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local application input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_JOBS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_JOBS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Ashby returned the job result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the job request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local job input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_JOB_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_JOB_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Ashby returned the job result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the job request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local job input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_JOBS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_JOBS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Ashby returned the job result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the job request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local job input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CANDIDATE_NOTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CANDIDATE_NOTES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Ashby returned the candidate's note page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the note list.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Candidate ID or pagination fields or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CANDIDATE_PROJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CANDIDATE_PROJECTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Ashby returned the candidate's projects.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the project list.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Candidate ID or page fields or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_CANDIDATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_CANDIDATES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Ashby returned matching candidates.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby definitively rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Search fields or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CANDIDATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CANDIDATES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Ashby returned the candidate page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local page input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CANDIDATE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CANDIDATE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Ashby returned the candidate.", False),
        BranchDefinition(NOT_FOUND, "Ashby did not expose the candidate.", True),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
