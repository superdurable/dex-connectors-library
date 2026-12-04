# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ApplicationFeedbackPage, ApplicationFeedbackSummary, ApplicationPage, ApplicationSummary, CancelInterviewEventInput, CancelInterviewScheduleInput, CandidateNotePage, CandidateNoteSummary, CandidatePage, CandidateProfile, CandidateProjectInput, CandidateProjectPage, CandidateProjectSummary, CandidateSearchResults, CandidateTagInput, ChangeApplicationStageInput, CreateApplicationInput, CreateCandidateInput, CreateCandidateNoteInput, CreateInterviewScheduleInput, CreateJobInput, DeleteApplicationInput, DeletedApplication, FeedbackFieldSubmission, FeedbackRequestReceipt, FeedbackSubmissionReceipt, GetApplicationInput, GetCandidateInput, GetInterviewInput, GetInterviewScheduleInput, GetJobInput, InterviewPage, InterviewScheduleEvent, InterviewScheduleInterviewer, InterviewSchedulePage, InterviewScheduleSummary, InterviewSummary, JobPage, JobSearchResults, JobSummary, ListApplicationFeedbackInput, ListApplicationsInput, ListCandidateNotesInput, ListCandidateProjectsInput, ListCandidatesInput, ListInterviewSchedulesInput, ListInterviewsInput, ListJobsInput, RequestApplicationFeedbackInput, SearchCandidatesInput, SearchJobsInput, SetApplicationSourceInput, SetJobStatusInput, SubmitApplicationFeedbackInput, TransferApplicationInput, UpdateCandidateInput, UpdateJobTitleInput
from .definitions import CONNECTOR_ID, ADDED, ADD_CANDIDATE_PROJECT_DEFINITION, ADD_CANDIDATE_TAG_DEFINITION, CANCELLED, CANCEL_INTERVIEW_EVENT_DEFINITION, CANCEL_INTERVIEW_SCHEDULE_DEFINITION, CHANGED, CHANGE_APPLICATION_STAGE_DEFINITION, CREATED, CREATE_APPLICATION_DEFINITION, CREATE_CANDIDATE_DEFINITION, CREATE_CANDIDATE_NOTE_DEFINITION, CREATE_INTERVIEW_SCHEDULE_DEFINITION, CREATE_JOB_DEFINITION, DEFECT, DELETED, DELETE_APPLICATION_DEFINITION, FOUND, GET_APPLICATION_DEFINITION, GET_CANDIDATE_DEFINITION, GET_INTERVIEW_DEFINITION, GET_INTERVIEW_SCHEDULE_DEFINITION, GET_JOB_DEFINITION, INVALID_RESPONSE, LISTED, LIST_APPLICATIONS_DEFINITION, LIST_APPLICATION_FEEDBACK_DEFINITION, LIST_CANDIDATES_DEFINITION, LIST_CANDIDATE_NOTES_DEFINITION, LIST_CANDIDATE_PROJECTS_DEFINITION, LIST_INTERVIEWS_DEFINITION, LIST_INTERVIEW_SCHEDULES_DEFINITION, LIST_JOBS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, REMOVED, REMOVE_CANDIDATE_PROJECT_DEFINITION, REMOVE_CANDIDATE_TAG_DEFINITION, REQUESTED, REQUEST_APPLICATION_FEEDBACK_DEFINITION, SEARCH_CANDIDATES_DEFINITION, SEARCH_JOBS_DEFINITION, SET, SET_APPLICATION_SOURCE_DEFINITION, SET_JOB_STATUS_DEFINITION, SUBMITTED, SUBMIT_APPLICATION_FEEDBACK_DEFINITION, TRANSFERRED, TRANSFER_APPLICATION_DEFINITION, UNCERTAIN, UPDATED, UPDATE_CANDIDATE_DEFINITION, UPDATE_JOB_TITLE_DEFINITION

def list_application_feedback_listed(value: ApplicationFeedbackPage, failure: Failure | None = None) -> Case[ApplicationFeedbackPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_application_feedback_listed, '__module__', "dex_connectors.ashby.ashbymock")

def list_application_feedback_provider_rejected(value: ApplicationFeedbackPage, failure: Failure | None = None) -> Case[ApplicationFeedbackPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_application_feedback_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def list_application_feedback_invalid_response(value: ApplicationFeedbackPage, failure: Failure | None = None) -> Case[ApplicationFeedbackPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_application_feedback_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def list_application_feedback_defect(value: ApplicationFeedbackPage, failure: Failure | None = None) -> Case[ApplicationFeedbackPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_application_feedback_defect, '__module__', "dex_connectors.ashby.ashbymock")

def list_application_feedback_retry(failure: Failure, after_seconds: float = 0) -> Case[ApplicationFeedbackPage]:
    return Case.retry(failure, after_seconds)

setattr(list_application_feedback_retry, '__module__', "dex_connectors.ashby.ashbymock")

def list_application_feedback_listed_default() -> Case[ApplicationFeedbackPage]:
    return Case.branch_result(LISTED, ApplicationFeedbackPage(feedback=(ApplicationFeedbackSummary(id='ba64ac47-0a10-4b67-a422-8aa031dd636c', application_id='6d724bc1-2587-4915-adb3-d70c1dd940db', interview_id='ac0b2c21-70a2-4c02-93ac-41d932b43af5', interview_event_id='0f2b7d01-a67a-4cef-a82c-cd8c3b0a232f', submitted_at='2024-01-16T10:30:00.000Z'),), more_data_available=False))

setattr(list_application_feedback_listed_default, '__module__', "dex_connectors.ashby.ashbymock")

def request_application_feedback_requested(value: FeedbackRequestReceipt, failure: Failure | None = None) -> Case[FeedbackRequestReceipt]:
    return Case.branch_result(REQUESTED, value, failure)

setattr(request_application_feedback_requested, '__module__', "dex_connectors.ashby.ashbymock")

def request_application_feedback_provider_rejected(value: FeedbackRequestReceipt, failure: Failure | None = None) -> Case[FeedbackRequestReceipt]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(request_application_feedback_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def request_application_feedback_uncertain(value: FeedbackRequestReceipt, failure: Failure) -> Case[FeedbackRequestReceipt]:
    return Case.uncertain(value, failure)

setattr(request_application_feedback_uncertain, '__module__', "dex_connectors.ashby.ashbymock")

def request_application_feedback_defect(value: FeedbackRequestReceipt, failure: Failure | None = None) -> Case[FeedbackRequestReceipt]:
    return Case.branch_result(DEFECT, value, failure)

setattr(request_application_feedback_defect, '__module__', "dex_connectors.ashby.ashbymock")

def request_application_feedback_retry(failure: Failure, after_seconds: float = 0) -> Case[FeedbackRequestReceipt]:
    return Case.retry(failure, after_seconds)

setattr(request_application_feedback_retry, '__module__', "dex_connectors.ashby.ashbymock")

def request_application_feedback_requested_default() -> Case[FeedbackRequestReceipt]:
    return Case.branch_result(REQUESTED, FeedbackRequestReceipt(application_id='6d724bc1-2587-4915-adb3-d70c1dd940db', interview_event_id='0f2b7d01-a67a-4cef-a82c-cd8c3b0a232f', interviewer_user_id='85b89d6e-02e5-4aca-bcc7-f4d2773a30df'))

setattr(request_application_feedback_requested_default, '__module__', "dex_connectors.ashby.ashbymock")

def submit_application_feedback_submitted(value: FeedbackSubmissionReceipt, failure: Failure | None = None) -> Case[FeedbackSubmissionReceipt]:
    return Case.branch_result(SUBMITTED, value, failure)

setattr(submit_application_feedback_submitted, '__module__', "dex_connectors.ashby.ashbymock")

def submit_application_feedback_provider_rejected(value: FeedbackSubmissionReceipt, failure: Failure | None = None) -> Case[FeedbackSubmissionReceipt]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(submit_application_feedback_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def submit_application_feedback_invalid_response(value: FeedbackSubmissionReceipt, failure: Failure | None = None) -> Case[FeedbackSubmissionReceipt]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(submit_application_feedback_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def submit_application_feedback_defect(value: FeedbackSubmissionReceipt, failure: Failure | None = None) -> Case[FeedbackSubmissionReceipt]:
    return Case.branch_result(DEFECT, value, failure)

setattr(submit_application_feedback_defect, '__module__', "dex_connectors.ashby.ashbymock")

def submit_application_feedback_retry(failure: Failure, after_seconds: float = 0) -> Case[FeedbackSubmissionReceipt]:
    return Case.retry(failure, after_seconds)

setattr(submit_application_feedback_retry, '__module__', "dex_connectors.ashby.ashbymock")

def submit_application_feedback_submitted_default() -> Case[FeedbackSubmissionReceipt]:
    return Case.branch_result(SUBMITTED, FeedbackSubmissionReceipt(submission_id='183b9b59-2e49-4de6-bfc4-53ce10b9b281'))

setattr(submit_application_feedback_submitted_default, '__module__', "dex_connectors.ashby.ashbymock")

def list_interviews_listed(value: InterviewPage, failure: Failure | None = None) -> Case[InterviewPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_interviews_listed, '__module__', "dex_connectors.ashby.ashbymock")

def list_interviews_provider_rejected(value: InterviewPage, failure: Failure | None = None) -> Case[InterviewPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_interviews_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def list_interviews_invalid_response(value: InterviewPage, failure: Failure | None = None) -> Case[InterviewPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_interviews_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def list_interviews_defect(value: InterviewPage, failure: Failure | None = None) -> Case[InterviewPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_interviews_defect, '__module__', "dex_connectors.ashby.ashbymock")

def list_interviews_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewPage]:
    return Case.retry(failure, after_seconds)

setattr(list_interviews_retry, '__module__', "dex_connectors.ashby.ashbymock")

def list_interviews_listed_default() -> Case[InterviewPage]:
    return Case.branch_result(LISTED, InterviewPage(interviews=(InterviewSummary(id='ac0b2c21-70a2-4c02-93ac-41d932b43af5', title='Technical Interview', type='Interview', job_id='1be42b8e-cafd-4beb-8121-f4981eb20f42'),), more_data_available=False))

setattr(list_interviews_listed_default, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_found(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_interview_found, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_provider_rejected(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_interview_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_invalid_response(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_interview_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_defect(value: InterviewSummary, failure: Failure | None = None) -> Case[InterviewSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_interview_defect, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_interview_retry, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_found_default() -> Case[InterviewSummary]:
    return Case.branch_result(FOUND, InterviewSummary(id='ac0b2c21-70a2-4c02-93ac-41d932b43af5', title='Technical Interview', type='Interview', job_id='1be42b8e-cafd-4beb-8121-f4981eb20f42'))

setattr(get_interview_found_default, '__module__', "dex_connectors.ashby.ashbymock")

def list_interview_schedules_listed(value: InterviewSchedulePage, failure: Failure | None = None) -> Case[InterviewSchedulePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_interview_schedules_listed, '__module__', "dex_connectors.ashby.ashbymock")

def list_interview_schedules_provider_rejected(value: InterviewSchedulePage, failure: Failure | None = None) -> Case[InterviewSchedulePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_interview_schedules_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def list_interview_schedules_invalid_response(value: InterviewSchedulePage, failure: Failure | None = None) -> Case[InterviewSchedulePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_interview_schedules_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def list_interview_schedules_defect(value: InterviewSchedulePage, failure: Failure | None = None) -> Case[InterviewSchedulePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_interview_schedules_defect, '__module__', "dex_connectors.ashby.ashbymock")

def list_interview_schedules_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewSchedulePage]:
    return Case.retry(failure, after_seconds)

setattr(list_interview_schedules_retry, '__module__', "dex_connectors.ashby.ashbymock")

def list_interview_schedules_listed_default() -> Case[InterviewSchedulePage]:
    return Case.branch_result(LISTED, InterviewSchedulePage(schedules=(InterviewScheduleSummary(id='22d41b5a-f30f-4ec7-9a6c-e3b84be454ca', application_id='6d724bc1-2587-4915-adb3-d70c1dd940db', interview_stage_id='c153b3e9-8b97-4fc0-bad1-6c654122c1f8', status='Scheduled', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'),), more_data_available=False))

setattr(list_interview_schedules_listed_default, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_schedule_found(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_interview_schedule_found, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_schedule_provider_rejected(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_interview_schedule_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_schedule_invalid_response(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_interview_schedule_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_schedule_defect(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_interview_schedule_defect, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_schedule_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewScheduleSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_interview_schedule_retry, '__module__', "dex_connectors.ashby.ashbymock")

def get_interview_schedule_found_default() -> Case[InterviewScheduleSummary]:
    return Case.branch_result(FOUND, InterviewScheduleSummary(id='22d41b5a-f30f-4ec7-9a6c-e3b84be454ca', application_id='6d724bc1-2587-4915-adb3-d70c1dd940db', interview_stage_id='c153b3e9-8b97-4fc0-bad1-6c654122c1f8', status='Scheduled', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(get_interview_schedule_found_default, '__module__', "dex_connectors.ashby.ashbymock")

def create_interview_schedule_created(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_interview_schedule_created, '__module__', "dex_connectors.ashby.ashbymock")

def create_interview_schedule_provider_rejected(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_interview_schedule_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def create_interview_schedule_uncertain(value: InterviewScheduleSummary, failure: Failure) -> Case[InterviewScheduleSummary]:
    return Case.uncertain(value, failure)

setattr(create_interview_schedule_uncertain, '__module__', "dex_connectors.ashby.ashbymock")

def create_interview_schedule_defect(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_interview_schedule_defect, '__module__', "dex_connectors.ashby.ashbymock")

def create_interview_schedule_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewScheduleSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_interview_schedule_retry, '__module__', "dex_connectors.ashby.ashbymock")

def create_interview_schedule_created_default() -> Case[InterviewScheduleSummary]:
    return Case.branch_result(CREATED, InterviewScheduleSummary(id='22d41b5a-f30f-4ec7-9a6c-e3b84be454ca', application_id='6d724bc1-2587-4915-adb3-d70c1dd940db', interview_stage_id='c153b3e9-8b97-4fc0-bad1-6c654122c1f8', status='Scheduled', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(create_interview_schedule_created_default, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_schedule_cancelled(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(CANCELLED, value, failure)

setattr(cancel_interview_schedule_cancelled, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_schedule_provider_rejected(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_interview_schedule_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_schedule_invalid_response(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_interview_schedule_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_schedule_defect(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_interview_schedule_defect, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_schedule_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewScheduleSummary]:
    return Case.retry(failure, after_seconds)

setattr(cancel_interview_schedule_retry, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_schedule_cancelled_default() -> Case[InterviewScheduleSummary]:
    return Case.branch_result(CANCELLED, InterviewScheduleSummary(id='22d41b5a-f30f-4ec7-9a6c-e3b84be454ca', application_id='6d724bc1-2587-4915-adb3-d70c1dd940db', interview_stage_id='c153b3e9-8b97-4fc0-bad1-6c654122c1f8', status='Cancelled', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(cancel_interview_schedule_cancelled_default, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_event_cancelled(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(CANCELLED, value, failure)

setattr(cancel_interview_event_cancelled, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_event_provider_rejected(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_interview_event_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_event_invalid_response(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_interview_event_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_event_defect(value: InterviewScheduleSummary, failure: Failure | None = None) -> Case[InterviewScheduleSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_interview_event_defect, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_event_retry(failure: Failure, after_seconds: float = 0) -> Case[InterviewScheduleSummary]:
    return Case.retry(failure, after_seconds)

setattr(cancel_interview_event_retry, '__module__', "dex_connectors.ashby.ashbymock")

def cancel_interview_event_cancelled_default() -> Case[InterviewScheduleSummary]:
    return Case.branch_result(CANCELLED, InterviewScheduleSummary(id='22d41b5a-f30f-4ec7-9a6c-e3b84be454ca', application_id='6d724bc1-2587-4915-adb3-d70c1dd940db', interview_stage_id='c153b3e9-8b97-4fc0-bad1-6c654122c1f8', status='Scheduled', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(cancel_interview_event_cancelled_default, '__module__', "dex_connectors.ashby.ashbymock")

def list_applications_listed(value: ApplicationPage, failure: Failure | None = None) -> Case[ApplicationPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_applications_listed, '__module__', "dex_connectors.ashby.ashbymock")

def list_applications_provider_rejected(value: ApplicationPage, failure: Failure | None = None) -> Case[ApplicationPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_applications_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def list_applications_invalid_response(value: ApplicationPage, failure: Failure | None = None) -> Case[ApplicationPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_applications_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def list_applications_defect(value: ApplicationPage, failure: Failure | None = None) -> Case[ApplicationPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_applications_defect, '__module__', "dex_connectors.ashby.ashbymock")

def list_applications_retry(failure: Failure, after_seconds: float = 0) -> Case[ApplicationPage]:
    return Case.retry(failure, after_seconds)

setattr(list_applications_retry, '__module__', "dex_connectors.ashby.ashbymock")

def list_applications_listed_default() -> Case[ApplicationPage]:
    return Case.branch_result(LISTED, ApplicationPage(applications=(ApplicationSummary(id='6d724bc1-2587-4915-adb3-d70c1dd940db', candidate_id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', job_id='1be42b8e-cafd-4beb-8121-f4981eb20f42', interview_stage_id='c153b3e9-8b97-4fc0-bad1-6c654122c1f8', status='Active', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'),), more_data_available=False))

setattr(list_applications_listed_default, '__module__', "dex_connectors.ashby.ashbymock")

def get_application_found(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_application_found, '__module__', "dex_connectors.ashby.ashbymock")

def get_application_provider_rejected(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_application_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def get_application_invalid_response(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_application_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def get_application_defect(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_application_defect, '__module__', "dex_connectors.ashby.ashbymock")

def get_application_retry(failure: Failure, after_seconds: float = 0) -> Case[ApplicationSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_application_retry, '__module__', "dex_connectors.ashby.ashbymock")

def get_application_found_default() -> Case[ApplicationSummary]:
    return Case.branch_result(FOUND, ApplicationSummary(id='6d724bc1-2587-4915-adb3-d70c1dd940db', candidate_id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', job_id='1be42b8e-cafd-4beb-8121-f4981eb20f42', interview_stage_id='c153b3e9-8b97-4fc0-bad1-6c654122c1f8', status='Active', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(get_application_found_default, '__module__', "dex_connectors.ashby.ashbymock")

def create_application_created(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_application_created, '__module__', "dex_connectors.ashby.ashbymock")

def create_application_provider_rejected(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_application_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def create_application_uncertain(value: ApplicationSummary, failure: Failure) -> Case[ApplicationSummary]:
    return Case.uncertain(value, failure)

setattr(create_application_uncertain, '__module__', "dex_connectors.ashby.ashbymock")

def create_application_defect(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_application_defect, '__module__', "dex_connectors.ashby.ashbymock")

def create_application_retry(failure: Failure, after_seconds: float = 0) -> Case[ApplicationSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_application_retry, '__module__', "dex_connectors.ashby.ashbymock")

def create_application_created_default() -> Case[ApplicationSummary]:
    return Case.branch_result(CREATED, ApplicationSummary(id='6d724bc1-2587-4915-adb3-d70c1dd940db', candidate_id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', job_id='1be42b8e-cafd-4beb-8121-f4981eb20f42', interview_stage_id='c153b3e9-8b97-4fc0-bad1-6c654122c1f8', status='Lead', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(create_application_created_default, '__module__', "dex_connectors.ashby.ashbymock")

def change_application_stage_changed(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(CHANGED, value, failure)

setattr(change_application_stage_changed, '__module__', "dex_connectors.ashby.ashbymock")

def change_application_stage_provider_rejected(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(change_application_stage_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def change_application_stage_uncertain(value: ApplicationSummary, failure: Failure) -> Case[ApplicationSummary]:
    return Case.uncertain(value, failure)

setattr(change_application_stage_uncertain, '__module__', "dex_connectors.ashby.ashbymock")

def change_application_stage_defect(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(change_application_stage_defect, '__module__', "dex_connectors.ashby.ashbymock")

def change_application_stage_retry(failure: Failure, after_seconds: float = 0) -> Case[ApplicationSummary]:
    return Case.retry(failure, after_seconds)

setattr(change_application_stage_retry, '__module__', "dex_connectors.ashby.ashbymock")

def change_application_stage_changed_default() -> Case[ApplicationSummary]:
    return Case.branch_result(CHANGED, ApplicationSummary(id='6d724bc1-2587-4915-adb3-d70c1dd940db', candidate_id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', job_id='1be42b8e-cafd-4beb-8121-f4981eb20f42', interview_stage_id='c153b3e9-8b97-4fc0-bad1-6c654122c1f8', status='Active', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(change_application_stage_changed_default, '__module__', "dex_connectors.ashby.ashbymock")

def transfer_application_transferred(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(TRANSFERRED, value, failure)

setattr(transfer_application_transferred, '__module__', "dex_connectors.ashby.ashbymock")

def transfer_application_provider_rejected(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(transfer_application_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def transfer_application_invalid_response(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(transfer_application_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def transfer_application_defect(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(transfer_application_defect, '__module__', "dex_connectors.ashby.ashbymock")

def transfer_application_retry(failure: Failure, after_seconds: float = 0) -> Case[ApplicationSummary]:
    return Case.retry(failure, after_seconds)

setattr(transfer_application_retry, '__module__', "dex_connectors.ashby.ashbymock")

def transfer_application_transferred_default() -> Case[ApplicationSummary]:
    return Case.branch_result(TRANSFERRED, ApplicationSummary(id='6d724bc1-2587-4915-adb3-d70c1dd940db', candidate_id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', job_id='1be42b8e-cafd-4beb-8121-f4981eb20f42', interview_stage_id='c153b3e9-8b97-4fc0-bad1-6c654122c1f8', status='Active', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(transfer_application_transferred_default, '__module__', "dex_connectors.ashby.ashbymock")

def set_application_source_set(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(SET, value, failure)

setattr(set_application_source_set, '__module__', "dex_connectors.ashby.ashbymock")

def set_application_source_provider_rejected(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_application_source_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def set_application_source_invalid_response(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_application_source_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def set_application_source_defect(value: ApplicationSummary, failure: Failure | None = None) -> Case[ApplicationSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_application_source_defect, '__module__', "dex_connectors.ashby.ashbymock")

def set_application_source_retry(failure: Failure, after_seconds: float = 0) -> Case[ApplicationSummary]:
    return Case.retry(failure, after_seconds)

setattr(set_application_source_retry, '__module__', "dex_connectors.ashby.ashbymock")

def set_application_source_set_default() -> Case[ApplicationSummary]:
    return Case.branch_result(SET, ApplicationSummary(id='6d724bc1-2587-4915-adb3-d70c1dd940db', candidate_id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', job_id='1be42b8e-cafd-4beb-8121-f4981eb20f42', interview_stage_id='c153b3e9-8b97-4fc0-bad1-6c654122c1f8', status='Active', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(set_application_source_set_default, '__module__', "dex_connectors.ashby.ashbymock")

def delete_application_deleted(value: DeletedApplication, failure: Failure | None = None) -> Case[DeletedApplication]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_application_deleted, '__module__', "dex_connectors.ashby.ashbymock")

def delete_application_provider_rejected(value: DeletedApplication, failure: Failure | None = None) -> Case[DeletedApplication]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_application_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def delete_application_invalid_response(value: DeletedApplication, failure: Failure | None = None) -> Case[DeletedApplication]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_application_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def delete_application_defect(value: DeletedApplication, failure: Failure | None = None) -> Case[DeletedApplication]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_application_defect, '__module__', "dex_connectors.ashby.ashbymock")

def delete_application_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedApplication]:
    return Case.retry(failure, after_seconds)

setattr(delete_application_retry, '__module__', "dex_connectors.ashby.ashbymock")

def delete_application_deleted_default() -> Case[DeletedApplication]:
    return Case.branch_result(DELETED, DeletedApplication(application_id='6d724bc1-2587-4915-adb3-d70c1dd940db'))

setattr(delete_application_deleted_default, '__module__', "dex_connectors.ashby.ashbymock")

def list_jobs_listed(value: JobPage, failure: Failure | None = None) -> Case[JobPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_jobs_listed, '__module__', "dex_connectors.ashby.ashbymock")

def list_jobs_provider_rejected(value: JobPage, failure: Failure | None = None) -> Case[JobPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_jobs_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def list_jobs_invalid_response(value: JobPage, failure: Failure | None = None) -> Case[JobPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_jobs_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def list_jobs_defect(value: JobPage, failure: Failure | None = None) -> Case[JobPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_jobs_defect, '__module__', "dex_connectors.ashby.ashbymock")

def list_jobs_retry(failure: Failure, after_seconds: float = 0) -> Case[JobPage]:
    return Case.retry(failure, after_seconds)

setattr(list_jobs_retry, '__module__', "dex_connectors.ashby.ashbymock")

def list_jobs_listed_default() -> Case[JobPage]:
    return Case.branch_result(LISTED, JobPage(jobs=(JobSummary(id='1be42b8e-cafd-4beb-8121-f4981eb20f42', title='Software Engineer', status='Draft', created_at='2024-01-01T00:00:00.000Z', updated_at='2024-01-15T10:30:00.000Z'),), more_data_available=False))

setattr(list_jobs_listed_default, '__module__', "dex_connectors.ashby.ashbymock")

def get_job_found(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_job_found, '__module__', "dex_connectors.ashby.ashbymock")

def get_job_provider_rejected(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_job_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def get_job_invalid_response(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_job_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def get_job_defect(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_job_defect, '__module__', "dex_connectors.ashby.ashbymock")

def get_job_retry(failure: Failure, after_seconds: float = 0) -> Case[JobSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_job_retry, '__module__', "dex_connectors.ashby.ashbymock")

def get_job_found_default() -> Case[JobSummary]:
    return Case.branch_result(FOUND, JobSummary(id='1be42b8e-cafd-4beb-8121-f4981eb20f42', title='Software Engineer', status='Draft', created_at='2024-01-01T00:00:00.000Z', updated_at='2024-01-15T10:30:00.000Z'))

setattr(get_job_found_default, '__module__', "dex_connectors.ashby.ashbymock")

def search_jobs_found(value: JobSearchResults, failure: Failure | None = None) -> Case[JobSearchResults]:
    return Case.branch_result(FOUND, value, failure)

setattr(search_jobs_found, '__module__', "dex_connectors.ashby.ashbymock")

def search_jobs_provider_rejected(value: JobSearchResults, failure: Failure | None = None) -> Case[JobSearchResults]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_jobs_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def search_jobs_invalid_response(value: JobSearchResults, failure: Failure | None = None) -> Case[JobSearchResults]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_jobs_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def search_jobs_defect(value: JobSearchResults, failure: Failure | None = None) -> Case[JobSearchResults]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_jobs_defect, '__module__', "dex_connectors.ashby.ashbymock")

def search_jobs_retry(failure: Failure, after_seconds: float = 0) -> Case[JobSearchResults]:
    return Case.retry(failure, after_seconds)

setattr(search_jobs_retry, '__module__', "dex_connectors.ashby.ashbymock")

def search_jobs_found_default() -> Case[JobSearchResults]:
    return Case.branch_result(FOUND, JobSearchResults(jobs=(JobSummary(id='1be42b8e-cafd-4beb-8121-f4981eb20f42', title='Software Engineer', status='Draft', created_at='2024-01-01T00:00:00.000Z', updated_at='2024-01-15T10:30:00.000Z'),)))

setattr(search_jobs_found_default, '__module__', "dex_connectors.ashby.ashbymock")

def create_job_created(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_job_created, '__module__', "dex_connectors.ashby.ashbymock")

def create_job_provider_rejected(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_job_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def create_job_uncertain(value: JobSummary, failure: Failure) -> Case[JobSummary]:
    return Case.uncertain(value, failure)

setattr(create_job_uncertain, '__module__', "dex_connectors.ashby.ashbymock")

def create_job_defect(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_job_defect, '__module__', "dex_connectors.ashby.ashbymock")

def create_job_retry(failure: Failure, after_seconds: float = 0) -> Case[JobSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_job_retry, '__module__', "dex_connectors.ashby.ashbymock")

def create_job_created_default() -> Case[JobSummary]:
    return Case.branch_result(CREATED, JobSummary(id='1be42b8e-cafd-4beb-8121-f4981eb20f42', title='Software Engineer', status='Draft', created_at='2024-01-01T00:00:00.000Z', updated_at='2024-01-15T10:30:00.000Z'))

setattr(create_job_created_default, '__module__', "dex_connectors.ashby.ashbymock")

def update_job_title_updated(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_job_title_updated, '__module__', "dex_connectors.ashby.ashbymock")

def update_job_title_provider_rejected(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_job_title_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def update_job_title_invalid_response(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_job_title_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def update_job_title_defect(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_job_title_defect, '__module__', "dex_connectors.ashby.ashbymock")

def update_job_title_retry(failure: Failure, after_seconds: float = 0) -> Case[JobSummary]:
    return Case.retry(failure, after_seconds)

setattr(update_job_title_retry, '__module__', "dex_connectors.ashby.ashbymock")

def update_job_title_updated_default() -> Case[JobSummary]:
    return Case.branch_result(UPDATED, JobSummary(id='1be42b8e-cafd-4beb-8121-f4981eb20f42', title='Software Engineer', status='Draft', created_at='2024-01-01T00:00:00.000Z', updated_at='2024-01-15T10:30:00.000Z'))

setattr(update_job_title_updated_default, '__module__', "dex_connectors.ashby.ashbymock")

def set_job_status_set(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(SET, value, failure)

setattr(set_job_status_set, '__module__', "dex_connectors.ashby.ashbymock")

def set_job_status_provider_rejected(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_job_status_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def set_job_status_invalid_response(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_job_status_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def set_job_status_defect(value: JobSummary, failure: Failure | None = None) -> Case[JobSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_job_status_defect, '__module__', "dex_connectors.ashby.ashbymock")

def set_job_status_retry(failure: Failure, after_seconds: float = 0) -> Case[JobSummary]:
    return Case.retry(failure, after_seconds)

setattr(set_job_status_retry, '__module__', "dex_connectors.ashby.ashbymock")

def set_job_status_set_default() -> Case[JobSummary]:
    return Case.branch_result(SET, JobSummary(id='1be42b8e-cafd-4beb-8121-f4981eb20f42', title='Software Engineer', status='Draft', created_at='2024-01-01T00:00:00.000Z', updated_at='2024-01-15T10:30:00.000Z'))

setattr(set_job_status_set_default, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_notes_listed(value: CandidateNotePage, failure: Failure | None = None) -> Case[CandidateNotePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_candidate_notes_listed, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_notes_provider_rejected(value: CandidateNotePage, failure: Failure | None = None) -> Case[CandidateNotePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_candidate_notes_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_notes_invalid_response(value: CandidateNotePage, failure: Failure | None = None) -> Case[CandidateNotePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_candidate_notes_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_notes_defect(value: CandidateNotePage, failure: Failure | None = None) -> Case[CandidateNotePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_candidate_notes_defect, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_notes_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidateNotePage]:
    return Case.retry(failure, after_seconds)

setattr(list_candidate_notes_retry, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_notes_listed_default() -> Case[CandidateNotePage]:
    return Case.branch_result(LISTED, CandidateNotePage(notes=(CandidateNoteSummary(id='5fa61e0b-3c4d-4e5f-9a0b-1c2d3e4f5a6b', created_at='2024-01-15T10:30:00.000Z', is_private=False),), more_data_available=False))

setattr(list_candidate_notes_listed_default, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_note_created(value: CandidateNoteSummary, failure: Failure | None = None) -> Case[CandidateNoteSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_candidate_note_created, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_note_provider_rejected(value: CandidateNoteSummary, failure: Failure | None = None) -> Case[CandidateNoteSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_candidate_note_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_note_uncertain(value: CandidateNoteSummary, failure: Failure) -> Case[CandidateNoteSummary]:
    return Case.uncertain(value, failure)

setattr(create_candidate_note_uncertain, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_note_defect(value: CandidateNoteSummary, failure: Failure | None = None) -> Case[CandidateNoteSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_candidate_note_defect, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_note_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidateNoteSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_candidate_note_retry, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_note_created_default() -> Case[CandidateNoteSummary]:
    return Case.branch_result(CREATED, CandidateNoteSummary(id='5fa61e0b-3c4d-4e5f-9a0b-1c2d3e4f5a6b', created_at='2024-01-15T10:30:00.000Z', is_private=False))

setattr(create_candidate_note_created_default, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_projects_listed(value: CandidateProjectPage, failure: Failure | None = None) -> Case[CandidateProjectPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_candidate_projects_listed, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_projects_provider_rejected(value: CandidateProjectPage, failure: Failure | None = None) -> Case[CandidateProjectPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_candidate_projects_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_projects_invalid_response(value: CandidateProjectPage, failure: Failure | None = None) -> Case[CandidateProjectPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_candidate_projects_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_projects_defect(value: CandidateProjectPage, failure: Failure | None = None) -> Case[CandidateProjectPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_candidate_projects_defect, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_projects_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidateProjectPage]:
    return Case.retry(failure, after_seconds)

setattr(list_candidate_projects_retry, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidate_projects_listed_default() -> Case[CandidateProjectPage]:
    return Case.branch_result(LISTED, CandidateProjectPage(projects=(CandidateProjectSummary(id='bcffca12-5b09-4a76-acf2-00a8e267b222', title='Senior Engineers', created_at='2024-01-15T10:30:00.000Z', is_archived=False),), more_data_available=False))

setattr(list_candidate_projects_listed_default, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_project_added(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_candidate_project_added, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_project_provider_rejected(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_candidate_project_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_project_invalid_response(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(add_candidate_project_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_project_defect(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_candidate_project_defect, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_project_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidateProfile]:
    return Case.retry(failure, after_seconds)

setattr(add_candidate_project_retry, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_project_added_default() -> Case[CandidateProfile]:
    return Case.branch_result(ADDED, CandidateProfile(id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', name='Example Candidate', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(add_candidate_project_added_default, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_project_removed(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_candidate_project_removed, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_project_provider_rejected(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_candidate_project_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_project_invalid_response(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(remove_candidate_project_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_project_defect(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_candidate_project_defect, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_project_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidateProfile]:
    return Case.retry(failure, after_seconds)

setattr(remove_candidate_project_retry, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_project_removed_default() -> Case[CandidateProfile]:
    return Case.branch_result(REMOVED, CandidateProfile(id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', name='Example Candidate', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(remove_candidate_project_removed_default, '__module__', "dex_connectors.ashby.ashbymock")

def search_candidates_found(value: CandidateSearchResults, failure: Failure | None = None) -> Case[CandidateSearchResults]:
    return Case.branch_result(FOUND, value, failure)

setattr(search_candidates_found, '__module__', "dex_connectors.ashby.ashbymock")

def search_candidates_provider_rejected(value: CandidateSearchResults, failure: Failure | None = None) -> Case[CandidateSearchResults]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_candidates_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def search_candidates_invalid_response(value: CandidateSearchResults, failure: Failure | None = None) -> Case[CandidateSearchResults]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_candidates_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def search_candidates_defect(value: CandidateSearchResults, failure: Failure | None = None) -> Case[CandidateSearchResults]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_candidates_defect, '__module__', "dex_connectors.ashby.ashbymock")

def search_candidates_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidateSearchResults]:
    return Case.retry(failure, after_seconds)

setattr(search_candidates_retry, '__module__', "dex_connectors.ashby.ashbymock")

def search_candidates_found_default() -> Case[CandidateSearchResults]:
    return Case.branch_result(FOUND, CandidateSearchResults(candidates=(CandidateProfile(id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', name='Example Candidate', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'),)))

setattr(search_candidates_found_default, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_created(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_candidate_created, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_provider_rejected(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_candidate_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_uncertain(value: CandidateProfile, failure: Failure) -> Case[CandidateProfile]:
    return Case.uncertain(value, failure)

setattr(create_candidate_uncertain, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_defect(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_candidate_defect, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidateProfile]:
    return Case.retry(failure, after_seconds)

setattr(create_candidate_retry, '__module__', "dex_connectors.ashby.ashbymock")

def create_candidate_created_default() -> Case[CandidateProfile]:
    return Case.branch_result(CREATED, CandidateProfile(id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', name='Example Candidate', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(create_candidate_created_default, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_tag_added(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(ADDED, value, failure)

setattr(add_candidate_tag_added, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_tag_provider_rejected(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(add_candidate_tag_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_tag_invalid_response(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(add_candidate_tag_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_tag_defect(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(add_candidate_tag_defect, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_tag_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidateProfile]:
    return Case.retry(failure, after_seconds)

setattr(add_candidate_tag_retry, '__module__', "dex_connectors.ashby.ashbymock")

def add_candidate_tag_added_default() -> Case[CandidateProfile]:
    return Case.branch_result(ADDED, CandidateProfile(id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', name='Example Candidate', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(add_candidate_tag_added_default, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_tag_removed(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(REMOVED, value, failure)

setattr(remove_candidate_tag_removed, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_tag_provider_rejected(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(remove_candidate_tag_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_tag_invalid_response(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(remove_candidate_tag_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_tag_defect(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(remove_candidate_tag_defect, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_tag_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidateProfile]:
    return Case.retry(failure, after_seconds)

setattr(remove_candidate_tag_retry, '__module__', "dex_connectors.ashby.ashbymock")

def remove_candidate_tag_removed_default() -> Case[CandidateProfile]:
    return Case.branch_result(REMOVED, CandidateProfile(id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', name='Example Candidate', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(remove_candidate_tag_removed_default, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidates_listed(value: CandidatePage, failure: Failure | None = None) -> Case[CandidatePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_candidates_listed, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidates_provider_rejected(value: CandidatePage, failure: Failure | None = None) -> Case[CandidatePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_candidates_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidates_invalid_response(value: CandidatePage, failure: Failure | None = None) -> Case[CandidatePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_candidates_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidates_defect(value: CandidatePage, failure: Failure | None = None) -> Case[CandidatePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_candidates_defect, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidates_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidatePage]:
    return Case.retry(failure, after_seconds)

setattr(list_candidates_retry, '__module__', "dex_connectors.ashby.ashbymock")

def list_candidates_listed_default() -> Case[CandidatePage]:
    return Case.branch_result(LISTED, CandidatePage(candidates=(CandidateProfile(id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', name='Example Candidate', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'),), more_data_available=False))

setattr(list_candidates_listed_default, '__module__', "dex_connectors.ashby.ashbymock")

def update_candidate_updated(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_candidate_updated, '__module__', "dex_connectors.ashby.ashbymock")

def update_candidate_not_found(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_candidate_not_found, '__module__', "dex_connectors.ashby.ashbymock")

def update_candidate_provider_rejected(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_candidate_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def update_candidate_invalid_response(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_candidate_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def update_candidate_defect(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_candidate_defect, '__module__', "dex_connectors.ashby.ashbymock")

def update_candidate_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidateProfile]:
    return Case.retry(failure, after_seconds)

setattr(update_candidate_retry, '__module__', "dex_connectors.ashby.ashbymock")

def update_candidate_updated_default() -> Case[CandidateProfile]:
    return Case.branch_result(UPDATED, CandidateProfile(id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', name='Updated Candidate', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(update_candidate_updated_default, '__module__', "dex_connectors.ashby.ashbymock")

def get_candidate_found(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_candidate_found, '__module__', "dex_connectors.ashby.ashbymock")

def get_candidate_not_found(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_candidate_not_found, '__module__', "dex_connectors.ashby.ashbymock")

def get_candidate_provider_rejected(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_candidate_provider_rejected, '__module__', "dex_connectors.ashby.ashbymock")

def get_candidate_invalid_response(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_candidate_invalid_response, '__module__', "dex_connectors.ashby.ashbymock")

def get_candidate_defect(value: CandidateProfile, failure: Failure | None = None) -> Case[CandidateProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_candidate_defect, '__module__', "dex_connectors.ashby.ashbymock")

def get_candidate_retry(failure: Failure, after_seconds: float = 0) -> Case[CandidateProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_candidate_retry, '__module__', "dex_connectors.ashby.ashbymock")

def get_candidate_found_default() -> Case[CandidateProfile]:
    return Case.branch_result(FOUND, CandidateProfile(id='e9ed20fd-d45f-4aad-8a00-a19bfba0083e', name='Example Candidate', created_at='2024-01-15T10:30:00.000Z', updated_at='2024-01-16T10:30:00.000Z'))

setattr(get_candidate_found_default, '__module__', "dex_connectors.ashby.ashbymock")


class Mock:

    def __init__(self, connection_name: str = "ashby") -> None:
        self.list_application_feedback_script: Query[ListApplicationFeedbackInput, ApplicationFeedbackPage] = Query(LIST_APPLICATION_FEEDBACK_DEFINITION)
        self.list_application_feedback_script.default(list_application_feedback_listed_default())
        self.request_application_feedback_script: Mutation[RequestApplicationFeedbackInput, FeedbackRequestReceipt] = Mutation(REQUEST_APPLICATION_FEEDBACK_DEFINITION)
        self.request_application_feedback_script.default(request_application_feedback_requested_default())
        self.submit_application_feedback_script: Mutation[SubmitApplicationFeedbackInput, FeedbackSubmissionReceipt] = Mutation(SUBMIT_APPLICATION_FEEDBACK_DEFINITION)
        self.submit_application_feedback_script.default(submit_application_feedback_submitted_default())
        self.list_interviews_script: Query[ListInterviewsInput, InterviewPage] = Query(LIST_INTERVIEWS_DEFINITION)
        self.list_interviews_script.default(list_interviews_listed_default())
        self.get_interview_script: Query[GetInterviewInput, InterviewSummary] = Query(GET_INTERVIEW_DEFINITION)
        self.get_interview_script.default(get_interview_found_default())
        self.list_interview_schedules_script: Query[ListInterviewSchedulesInput, InterviewSchedulePage] = Query(LIST_INTERVIEW_SCHEDULES_DEFINITION)
        self.list_interview_schedules_script.default(list_interview_schedules_listed_default())
        self.get_interview_schedule_script: Query[GetInterviewScheduleInput, InterviewScheduleSummary] = Query(GET_INTERVIEW_SCHEDULE_DEFINITION)
        self.get_interview_schedule_script.default(get_interview_schedule_found_default())
        self.create_interview_schedule_script: Mutation[CreateInterviewScheduleInput, InterviewScheduleSummary] = Mutation(CREATE_INTERVIEW_SCHEDULE_DEFINITION)
        self.create_interview_schedule_script.default(create_interview_schedule_created_default())
        self.cancel_interview_schedule_script: Mutation[CancelInterviewScheduleInput, InterviewScheduleSummary] = Mutation(CANCEL_INTERVIEW_SCHEDULE_DEFINITION)
        self.cancel_interview_schedule_script.default(cancel_interview_schedule_cancelled_default())
        self.cancel_interview_event_script: Mutation[CancelInterviewEventInput, InterviewScheduleSummary] = Mutation(CANCEL_INTERVIEW_EVENT_DEFINITION)
        self.cancel_interview_event_script.default(cancel_interview_event_cancelled_default())
        self.list_applications_script: Query[ListApplicationsInput, ApplicationPage] = Query(LIST_APPLICATIONS_DEFINITION)
        self.list_applications_script.default(list_applications_listed_default())
        self.get_application_script: Query[GetApplicationInput, ApplicationSummary] = Query(GET_APPLICATION_DEFINITION)
        self.get_application_script.default(get_application_found_default())
        self.create_application_script: Mutation[CreateApplicationInput, ApplicationSummary] = Mutation(CREATE_APPLICATION_DEFINITION)
        self.create_application_script.default(create_application_created_default())
        self.change_application_stage_script: Mutation[ChangeApplicationStageInput, ApplicationSummary] = Mutation(CHANGE_APPLICATION_STAGE_DEFINITION)
        self.change_application_stage_script.default(change_application_stage_changed_default())
        self.transfer_application_script: Mutation[TransferApplicationInput, ApplicationSummary] = Mutation(TRANSFER_APPLICATION_DEFINITION)
        self.transfer_application_script.default(transfer_application_transferred_default())
        self.set_application_source_script: Mutation[SetApplicationSourceInput, ApplicationSummary] = Mutation(SET_APPLICATION_SOURCE_DEFINITION)
        self.set_application_source_script.default(set_application_source_set_default())
        self.delete_application_script: Mutation[DeleteApplicationInput, DeletedApplication] = Mutation(DELETE_APPLICATION_DEFINITION)
        self.delete_application_script.default(delete_application_deleted_default())
        self.list_jobs_script: Query[ListJobsInput, JobPage] = Query(LIST_JOBS_DEFINITION)
        self.list_jobs_script.default(list_jobs_listed_default())
        self.get_job_script: Query[GetJobInput, JobSummary] = Query(GET_JOB_DEFINITION)
        self.get_job_script.default(get_job_found_default())
        self.search_jobs_script: Query[SearchJobsInput, JobSearchResults] = Query(SEARCH_JOBS_DEFINITION)
        self.search_jobs_script.default(search_jobs_found_default())
        self.create_job_script: Mutation[CreateJobInput, JobSummary] = Mutation(CREATE_JOB_DEFINITION)
        self.create_job_script.default(create_job_created_default())
        self.update_job_title_script: Mutation[UpdateJobTitleInput, JobSummary] = Mutation(UPDATE_JOB_TITLE_DEFINITION)
        self.update_job_title_script.default(update_job_title_updated_default())
        self.set_job_status_script: Mutation[SetJobStatusInput, JobSummary] = Mutation(SET_JOB_STATUS_DEFINITION)
        self.set_job_status_script.default(set_job_status_set_default())
        self.list_candidate_notes_script: Query[ListCandidateNotesInput, CandidateNotePage] = Query(LIST_CANDIDATE_NOTES_DEFINITION)
        self.list_candidate_notes_script.default(list_candidate_notes_listed_default())
        self.create_candidate_note_script: Mutation[CreateCandidateNoteInput, CandidateNoteSummary] = Mutation(CREATE_CANDIDATE_NOTE_DEFINITION)
        self.create_candidate_note_script.default(create_candidate_note_created_default())
        self.list_candidate_projects_script: Query[ListCandidateProjectsInput, CandidateProjectPage] = Query(LIST_CANDIDATE_PROJECTS_DEFINITION)
        self.list_candidate_projects_script.default(list_candidate_projects_listed_default())
        self.add_candidate_project_script: Mutation[CandidateProjectInput, CandidateProfile] = Mutation(ADD_CANDIDATE_PROJECT_DEFINITION)
        self.add_candidate_project_script.default(add_candidate_project_added_default())
        self.remove_candidate_project_script: Mutation[CandidateProjectInput, CandidateProfile] = Mutation(REMOVE_CANDIDATE_PROJECT_DEFINITION)
        self.remove_candidate_project_script.default(remove_candidate_project_removed_default())
        self.search_candidates_script: Query[SearchCandidatesInput, CandidateSearchResults] = Query(SEARCH_CANDIDATES_DEFINITION)
        self.search_candidates_script.default(search_candidates_found_default())
        self.create_candidate_script: Mutation[CreateCandidateInput, CandidateProfile] = Mutation(CREATE_CANDIDATE_DEFINITION)
        self.create_candidate_script.default(create_candidate_created_default())
        self.add_candidate_tag_script: Mutation[CandidateTagInput, CandidateProfile] = Mutation(ADD_CANDIDATE_TAG_DEFINITION)
        self.add_candidate_tag_script.default(add_candidate_tag_added_default())
        self.remove_candidate_tag_script: Mutation[CandidateTagInput, CandidateProfile] = Mutation(REMOVE_CANDIDATE_TAG_DEFINITION)
        self.remove_candidate_tag_script.default(remove_candidate_tag_removed_default())
        self.list_candidates_script: Query[ListCandidatesInput, CandidatePage] = Query(LIST_CANDIDATES_DEFINITION)
        self.list_candidates_script.default(list_candidates_listed_default())
        self.update_candidate_script: Mutation[UpdateCandidateInput, CandidateProfile] = Mutation(UPDATE_CANDIDATE_DEFINITION)
        self.update_candidate_script.default(update_candidate_updated_default())
        self.get_candidate_script: Query[GetCandidateInput, CandidateProfile] = Query(GET_CANDIDATE_DEFINITION)
        self.get_candidate_script.default(get_candidate_found_default())
        self._connection = new_connection_with_operations(
            list_application_feedback=self.list_application_feedback_script,
            request_application_feedback=self.request_application_feedback_script,
            submit_application_feedback=self.submit_application_feedback_script,
            list_interviews=self.list_interviews_script,
            get_interview=self.get_interview_script,
            list_interview_schedules=self.list_interview_schedules_script,
            get_interview_schedule=self.get_interview_schedule_script,
            create_interview_schedule=self.create_interview_schedule_script,
            cancel_interview_schedule=self.cancel_interview_schedule_script,
            cancel_interview_event=self.cancel_interview_event_script,
            list_applications=self.list_applications_script,
            get_application=self.get_application_script,
            create_application=self.create_application_script,
            change_application_stage=self.change_application_stage_script,
            transfer_application=self.transfer_application_script,
            set_application_source=self.set_application_source_script,
            delete_application=self.delete_application_script,
            list_jobs=self.list_jobs_script,
            get_job=self.get_job_script,
            search_jobs=self.search_jobs_script,
            create_job=self.create_job_script,
            update_job_title=self.update_job_title_script,
            set_job_status=self.set_job_status_script,
            list_candidate_notes=self.list_candidate_notes_script,
            create_candidate_note=self.create_candidate_note_script,
            list_candidate_projects=self.list_candidate_projects_script,
            add_candidate_project=self.add_candidate_project_script,
            remove_candidate_project=self.remove_candidate_project_script,
            search_candidates=self.search_candidates_script,
            create_candidate=self.create_candidate_script,
            add_candidate_tag=self.add_candidate_tag_script,
            remove_candidate_tag=self.remove_candidate_tag_script,
            list_candidates=self.list_candidates_script,
            update_candidate=self.update_candidate_script,
            get_candidate=self.get_candidate_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.ashby.ashbymock")

__all__ = [
    "Mock",
    "list_application_feedback_listed",
    "list_application_feedback_provider_rejected",
    "list_application_feedback_invalid_response",
    "list_application_feedback_defect",
    "list_application_feedback_retry",
    "list_application_feedback_listed_default",
    "request_application_feedback_requested",
    "request_application_feedback_provider_rejected",
    "request_application_feedback_uncertain",
    "request_application_feedback_defect",
    "request_application_feedback_retry",
    "request_application_feedback_requested_default",
    "submit_application_feedback_submitted",
    "submit_application_feedback_provider_rejected",
    "submit_application_feedback_invalid_response",
    "submit_application_feedback_defect",
    "submit_application_feedback_retry",
    "submit_application_feedback_submitted_default",
    "list_interviews_listed",
    "list_interviews_provider_rejected",
    "list_interviews_invalid_response",
    "list_interviews_defect",
    "list_interviews_retry",
    "list_interviews_listed_default",
    "get_interview_found",
    "get_interview_provider_rejected",
    "get_interview_invalid_response",
    "get_interview_defect",
    "get_interview_retry",
    "get_interview_found_default",
    "list_interview_schedules_listed",
    "list_interview_schedules_provider_rejected",
    "list_interview_schedules_invalid_response",
    "list_interview_schedules_defect",
    "list_interview_schedules_retry",
    "list_interview_schedules_listed_default",
    "get_interview_schedule_found",
    "get_interview_schedule_provider_rejected",
    "get_interview_schedule_invalid_response",
    "get_interview_schedule_defect",
    "get_interview_schedule_retry",
    "get_interview_schedule_found_default",
    "create_interview_schedule_created",
    "create_interview_schedule_provider_rejected",
    "create_interview_schedule_uncertain",
    "create_interview_schedule_defect",
    "create_interview_schedule_retry",
    "create_interview_schedule_created_default",
    "cancel_interview_schedule_cancelled",
    "cancel_interview_schedule_provider_rejected",
    "cancel_interview_schedule_invalid_response",
    "cancel_interview_schedule_defect",
    "cancel_interview_schedule_retry",
    "cancel_interview_schedule_cancelled_default",
    "cancel_interview_event_cancelled",
    "cancel_interview_event_provider_rejected",
    "cancel_interview_event_invalid_response",
    "cancel_interview_event_defect",
    "cancel_interview_event_retry",
    "cancel_interview_event_cancelled_default",
    "list_applications_listed",
    "list_applications_provider_rejected",
    "list_applications_invalid_response",
    "list_applications_defect",
    "list_applications_retry",
    "list_applications_listed_default",
    "get_application_found",
    "get_application_provider_rejected",
    "get_application_invalid_response",
    "get_application_defect",
    "get_application_retry",
    "get_application_found_default",
    "create_application_created",
    "create_application_provider_rejected",
    "create_application_uncertain",
    "create_application_defect",
    "create_application_retry",
    "create_application_created_default",
    "change_application_stage_changed",
    "change_application_stage_provider_rejected",
    "change_application_stage_uncertain",
    "change_application_stage_defect",
    "change_application_stage_retry",
    "change_application_stage_changed_default",
    "transfer_application_transferred",
    "transfer_application_provider_rejected",
    "transfer_application_invalid_response",
    "transfer_application_defect",
    "transfer_application_retry",
    "transfer_application_transferred_default",
    "set_application_source_set",
    "set_application_source_provider_rejected",
    "set_application_source_invalid_response",
    "set_application_source_defect",
    "set_application_source_retry",
    "set_application_source_set_default",
    "delete_application_deleted",
    "delete_application_provider_rejected",
    "delete_application_invalid_response",
    "delete_application_defect",
    "delete_application_retry",
    "delete_application_deleted_default",
    "list_jobs_listed",
    "list_jobs_provider_rejected",
    "list_jobs_invalid_response",
    "list_jobs_defect",
    "list_jobs_retry",
    "list_jobs_listed_default",
    "get_job_found",
    "get_job_provider_rejected",
    "get_job_invalid_response",
    "get_job_defect",
    "get_job_retry",
    "get_job_found_default",
    "search_jobs_found",
    "search_jobs_provider_rejected",
    "search_jobs_invalid_response",
    "search_jobs_defect",
    "search_jobs_retry",
    "search_jobs_found_default",
    "create_job_created",
    "create_job_provider_rejected",
    "create_job_uncertain",
    "create_job_defect",
    "create_job_retry",
    "create_job_created_default",
    "update_job_title_updated",
    "update_job_title_provider_rejected",
    "update_job_title_invalid_response",
    "update_job_title_defect",
    "update_job_title_retry",
    "update_job_title_updated_default",
    "set_job_status_set",
    "set_job_status_provider_rejected",
    "set_job_status_invalid_response",
    "set_job_status_defect",
    "set_job_status_retry",
    "set_job_status_set_default",
    "list_candidate_notes_listed",
    "list_candidate_notes_provider_rejected",
    "list_candidate_notes_invalid_response",
    "list_candidate_notes_defect",
    "list_candidate_notes_retry",
    "list_candidate_notes_listed_default",
    "create_candidate_note_created",
    "create_candidate_note_provider_rejected",
    "create_candidate_note_uncertain",
    "create_candidate_note_defect",
    "create_candidate_note_retry",
    "create_candidate_note_created_default",
    "list_candidate_projects_listed",
    "list_candidate_projects_provider_rejected",
    "list_candidate_projects_invalid_response",
    "list_candidate_projects_defect",
    "list_candidate_projects_retry",
    "list_candidate_projects_listed_default",
    "add_candidate_project_added",
    "add_candidate_project_provider_rejected",
    "add_candidate_project_invalid_response",
    "add_candidate_project_defect",
    "add_candidate_project_retry",
    "add_candidate_project_added_default",
    "remove_candidate_project_removed",
    "remove_candidate_project_provider_rejected",
    "remove_candidate_project_invalid_response",
    "remove_candidate_project_defect",
    "remove_candidate_project_retry",
    "remove_candidate_project_removed_default",
    "search_candidates_found",
    "search_candidates_provider_rejected",
    "search_candidates_invalid_response",
    "search_candidates_defect",
    "search_candidates_retry",
    "search_candidates_found_default",
    "create_candidate_created",
    "create_candidate_provider_rejected",
    "create_candidate_uncertain",
    "create_candidate_defect",
    "create_candidate_retry",
    "create_candidate_created_default",
    "add_candidate_tag_added",
    "add_candidate_tag_provider_rejected",
    "add_candidate_tag_invalid_response",
    "add_candidate_tag_defect",
    "add_candidate_tag_retry",
    "add_candidate_tag_added_default",
    "remove_candidate_tag_removed",
    "remove_candidate_tag_provider_rejected",
    "remove_candidate_tag_invalid_response",
    "remove_candidate_tag_defect",
    "remove_candidate_tag_retry",
    "remove_candidate_tag_removed_default",
    "list_candidates_listed",
    "list_candidates_provider_rejected",
    "list_candidates_invalid_response",
    "list_candidates_defect",
    "list_candidates_retry",
    "list_candidates_listed_default",
    "update_candidate_updated",
    "update_candidate_not_found",
    "update_candidate_provider_rejected",
    "update_candidate_invalid_response",
    "update_candidate_defect",
    "update_candidate_retry",
    "update_candidate_updated_default",
    "get_candidate_found",
    "get_candidate_not_found",
    "get_candidate_provider_rejected",
    "get_candidate_invalid_response",
    "get_candidate_defect",
    "get_candidate_retry",
    "get_candidate_found_default",
]
