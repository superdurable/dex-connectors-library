# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "ashby"
PROVIDER = "ashby"
LIST_APPLICATION_FEEDBACK_OPERATION_ID = "listApplicationFeedback"
REQUEST_APPLICATION_FEEDBACK_OPERATION_ID = "requestApplicationFeedback"
SUBMIT_APPLICATION_FEEDBACK_OPERATION_ID = "submitApplicationFeedback"
LIST_INTERVIEWS_OPERATION_ID = "listInterviews"
GET_INTERVIEW_OPERATION_ID = "getInterview"
LIST_INTERVIEW_SCHEDULES_OPERATION_ID = "listInterviewSchedules"
GET_INTERVIEW_SCHEDULE_OPERATION_ID = "getInterviewSchedule"
CREATE_INTERVIEW_SCHEDULE_OPERATION_ID = "createInterviewSchedule"
CANCEL_INTERVIEW_SCHEDULE_OPERATION_ID = "cancelInterviewSchedule"
CANCEL_INTERVIEW_EVENT_OPERATION_ID = "cancelInterviewEvent"
LIST_APPLICATIONS_OPERATION_ID = "listApplications"
GET_APPLICATION_OPERATION_ID = "getApplication"
CREATE_APPLICATION_OPERATION_ID = "createApplication"
CHANGE_APPLICATION_STAGE_OPERATION_ID = "changeApplicationStage"
TRANSFER_APPLICATION_OPERATION_ID = "transferApplication"
SET_APPLICATION_SOURCE_OPERATION_ID = "setApplicationSource"
DELETE_APPLICATION_OPERATION_ID = "deleteApplication"
LIST_JOBS_OPERATION_ID = "listJobs"
GET_JOB_OPERATION_ID = "getJob"
SEARCH_JOBS_OPERATION_ID = "searchJobs"
CREATE_JOB_OPERATION_ID = "createJob"
UPDATE_JOB_TITLE_OPERATION_ID = "updateJobTitle"
SET_JOB_STATUS_OPERATION_ID = "setJobStatus"
LIST_CANDIDATE_NOTES_OPERATION_ID = "listCandidateNotes"
CREATE_CANDIDATE_NOTE_OPERATION_ID = "createCandidateNote"
LIST_CANDIDATE_PROJECTS_OPERATION_ID = "listCandidateProjects"
ADD_CANDIDATE_PROJECT_OPERATION_ID = "addCandidateProject"
REMOVE_CANDIDATE_PROJECT_OPERATION_ID = "removeCandidateProject"
SEARCH_CANDIDATES_OPERATION_ID = "searchCandidates"
CREATE_CANDIDATE_OPERATION_ID = "createCandidate"
ADD_CANDIDATE_TAG_OPERATION_ID = "addCandidateTag"
REMOVE_CANDIDATE_TAG_OPERATION_ID = "removeCandidateTag"
LIST_CANDIDATES_OPERATION_ID = "listCandidates"
UPDATE_CANDIDATE_OPERATION_ID = "updateCandidate"
GET_CANDIDATE_OPERATION_ID = "getCandidate"
ADDED = "added"
CANCELLED = "cancelled"
CHANGED = "changed"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REMOVED = "removed"
REQUESTED = "requested"
SET = "set"
SUBMITTED = "submitted"
TRANSFERRED = "transferred"
UNCERTAIN = "uncertain"
UPDATED = "updated"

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

REQUEST_APPLICATION_FEEDBACK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REQUEST_APPLICATION_FEEDBACK_OPERATION_ID),
    (
        BranchDefinition(REQUESTED, "Ashby returned the feedback result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the feedback request.", True),
        BranchDefinition(UNCERTAIN, "The feedback request may have been created but the send cap was reached.", True),
        BranchDefinition(DEFECT, "Local feedback input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SUBMIT_APPLICATION_FEEDBACK_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SUBMIT_APPLICATION_FEEDBACK_OPERATION_ID),
    (
        BranchDefinition(SUBMITTED, "Ashby returned the feedback result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the feedback request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local feedback input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_INTERVIEW_SCHEDULE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_INTERVIEW_SCHEDULE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Ashby returned the interview result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the interview request.", True),
        BranchDefinition(UNCERTAIN, "The interview may have been scheduled but the send cap was reached.", True),
        BranchDefinition(DEFECT, "Local interview input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CANCEL_INTERVIEW_SCHEDULE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_INTERVIEW_SCHEDULE_OPERATION_ID),
    (
        BranchDefinition(CANCELLED, "Ashby returned the interview result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the interview request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local interview input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CANCEL_INTERVIEW_EVENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_INTERVIEW_EVENT_OPERATION_ID),
    (
        BranchDefinition(CANCELLED, "Ashby returned the interview result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the interview request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local interview input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_APPLICATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_APPLICATION_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Ashby returned the application result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the application request.", True),
        BranchDefinition(UNCERTAIN, "The application may have been created but the bounded send cap was reached.", True),
        BranchDefinition(DEFECT, "Local application input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CHANGE_APPLICATION_STAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CHANGE_APPLICATION_STAGE_OPERATION_ID),
    (
        BranchDefinition(CHANGED, "Ashby returned the application result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the application request.", True),
        BranchDefinition(UNCERTAIN, "A stage automation may have run but the application stage could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local application input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

TRANSFER_APPLICATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRANSFER_APPLICATION_OPERATION_ID),
    (
        BranchDefinition(TRANSFERRED, "Ashby returned the application result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the application request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local application input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SET_APPLICATION_SOURCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_APPLICATION_SOURCE_OPERATION_ID),
    (
        BranchDefinition(SET, "Ashby returned the application result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the application request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local application input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_APPLICATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_APPLICATION_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Ashby returned the application result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the application request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local application input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_JOB_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_JOB_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Ashby returned the job result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the job request.", True),
        BranchDefinition(UNCERTAIN, "The job may have been created but the bounded send cap was reached.", True),
        BranchDefinition(DEFECT, "Local job input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_JOB_TITLE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_JOB_TITLE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Ashby returned the job result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the job request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local job input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SET_JOB_STATUS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_JOB_STATUS_OPERATION_ID),
    (
        BranchDefinition(SET, "Ashby returned the job result.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the job request.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local job input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_CANDIDATE_NOTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CANDIDATE_NOTE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Ashby returned the new note identity.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby definitively rejected the note.", True),
        BranchDefinition(UNCERTAIN, "The note may have been created but the bounded send cap was reached.", True),
        BranchDefinition(DEFECT, "Candidate ID, note content, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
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

ADD_CANDIDATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_CANDIDATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(ADDED, "Ashby returned the candidate after project association.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby definitively rejected the project association.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Candidate or project ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMOVE_CANDIDATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_CANDIDATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "Ashby returned the candidate after removal.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby definitively rejected the project removal.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Candidate or project ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

CREATE_CANDIDATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CANDIDATE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Ashby returned the new candidate.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby definitively rejected the create request.", True),
        BranchDefinition(UNCERTAIN, "Ashby may have created a candidate but the bounded send cap was reached.", True),
        BranchDefinition(DEFECT, "Candidate name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

ADD_CANDIDATE_TAG_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_CANDIDATE_TAG_OPERATION_ID),
    (
        BranchDefinition(ADDED, "Ashby returned the tagged candidate.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby definitively rejected the tag addition.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Candidate or tag ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMOVE_CANDIDATE_TAG_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_CANDIDATE_TAG_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "Ashby returned the untagged candidate.", False),
        BranchDefinition(PROVIDER_REJECTED, "Ashby definitively rejected the tag removal.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Candidate or tag ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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

UPDATE_CANDIDATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CANDIDATE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Ashby returned the updated candidate.", False),
        BranchDefinition(NOT_FOUND, "Ashby did not expose the candidate.", True),
        BranchDefinition(PROVIDER_REJECTED, "Ashby conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Ashby returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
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
