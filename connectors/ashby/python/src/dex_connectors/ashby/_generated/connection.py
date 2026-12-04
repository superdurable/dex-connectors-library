# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ADD_CANDIDATE_PROJECT_DEFINITION, ADD_CANDIDATE_TAG_DEFINITION, CANCEL_INTERVIEW_EVENT_DEFINITION, CANCEL_INTERVIEW_SCHEDULE_DEFINITION, CHANGE_APPLICATION_STAGE_DEFINITION, CREATE_APPLICATION_DEFINITION, CREATE_CANDIDATE_DEFINITION, CREATE_CANDIDATE_NOTE_DEFINITION, CREATE_INTERVIEW_SCHEDULE_DEFINITION, CREATE_JOB_DEFINITION, DELETE_APPLICATION_DEFINITION, GET_APPLICATION_DEFINITION, GET_CANDIDATE_DEFINITION, GET_INTERVIEW_DEFINITION, GET_INTERVIEW_SCHEDULE_DEFINITION, GET_JOB_DEFINITION, LIST_APPLICATIONS_DEFINITION, LIST_APPLICATION_FEEDBACK_DEFINITION, LIST_CANDIDATES_DEFINITION, LIST_CANDIDATE_NOTES_DEFINITION, LIST_CANDIDATE_PROJECTS_DEFINITION, LIST_INTERVIEWS_DEFINITION, LIST_INTERVIEW_SCHEDULES_DEFINITION, LIST_JOBS_DEFINITION, REMOVE_CANDIDATE_PROJECT_DEFINITION, REMOVE_CANDIDATE_TAG_DEFINITION, REQUEST_APPLICATION_FEEDBACK_DEFINITION, SEARCH_CANDIDATES_DEFINITION, SEARCH_JOBS_DEFINITION, SET_APPLICATION_SOURCE_DEFINITION, SET_JOB_STATUS_DEFINITION, SUBMIT_APPLICATION_FEEDBACK_DEFINITION, TRANSFER_APPLICATION_DEFINITION, UPDATE_CANDIDATE_DEFINITION, UPDATE_JOB_TITLE_DEFINITION
from ..models import ApplicationFeedbackPage, ApplicationPage, ApplicationSummary, CancelInterviewEventInput, CancelInterviewScheduleInput, CandidateNotePage, CandidateNoteSummary, CandidatePage, CandidateProfile, CandidateProjectInput, CandidateProjectPage, CandidateSearchResults, CandidateTagInput, ChangeApplicationStageInput, CreateApplicationInput, CreateCandidateInput, CreateCandidateNoteInput, CreateInterviewScheduleInput, CreateJobInput, DeleteApplicationInput, DeletedApplication, FeedbackRequestReceipt, FeedbackSubmissionReceipt, GetApplicationInput, GetCandidateInput, GetInterviewInput, GetInterviewScheduleInput, GetJobInput, InterviewPage, InterviewSchedulePage, InterviewScheduleSummary, InterviewSummary, JobPage, JobSearchResults, JobSummary, ListApplicationFeedbackInput, ListApplicationsInput, ListCandidateNotesInput, ListCandidateProjectsInput, ListCandidatesInput, ListInterviewSchedulesInput, ListInterviewsInput, ListJobsInput, RequestApplicationFeedbackInput, SearchCandidatesInput, SearchJobsInput, SetApplicationSourceInput, SetJobStatusInput, SubmitApplicationFeedbackInput, TransferApplicationInput, UpdateCandidateInput, UpdateJobTitleInput

class Connection:

    __slots__ = ('_list_application_feedback', '_request_application_feedback', '_submit_application_feedback', '_list_interviews', '_get_interview', '_list_interview_schedules', '_get_interview_schedule', '_create_interview_schedule', '_cancel_interview_schedule', '_cancel_interview_event', '_list_applications', '_get_application', '_create_application', '_change_application_stage', '_transfer_application', '_set_application_source', '_delete_application', '_list_jobs', '_get_job', '_search_jobs', '_create_job', '_update_job_title', '_set_job_status', '_list_candidate_notes', '_create_candidate_note', '_list_candidate_projects', '_add_candidate_project', '_remove_candidate_project', '_search_candidates', '_create_candidate', '_add_candidate_tag', '_remove_candidate_tag', '_list_candidates', '_update_candidate', '_get_candidate', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_application_feedback: Query[ListApplicationFeedbackInput, ApplicationFeedbackPage],
        request_application_feedback: Mutation[RequestApplicationFeedbackInput, FeedbackRequestReceipt],
        submit_application_feedback: Mutation[SubmitApplicationFeedbackInput, FeedbackSubmissionReceipt],
        list_interviews: Query[ListInterviewsInput, InterviewPage],
        get_interview: Query[GetInterviewInput, InterviewSummary],
        list_interview_schedules: Query[ListInterviewSchedulesInput, InterviewSchedulePage],
        get_interview_schedule: Query[GetInterviewScheduleInput, InterviewScheduleSummary],
        create_interview_schedule: Mutation[CreateInterviewScheduleInput, InterviewScheduleSummary],
        cancel_interview_schedule: Mutation[CancelInterviewScheduleInput, InterviewScheduleSummary],
        cancel_interview_event: Mutation[CancelInterviewEventInput, InterviewScheduleSummary],
        list_applications: Query[ListApplicationsInput, ApplicationPage],
        get_application: Query[GetApplicationInput, ApplicationSummary],
        create_application: Mutation[CreateApplicationInput, ApplicationSummary],
        change_application_stage: Mutation[ChangeApplicationStageInput, ApplicationSummary],
        transfer_application: Mutation[TransferApplicationInput, ApplicationSummary],
        set_application_source: Mutation[SetApplicationSourceInput, ApplicationSummary],
        delete_application: Mutation[DeleteApplicationInput, DeletedApplication],
        list_jobs: Query[ListJobsInput, JobPage],
        get_job: Query[GetJobInput, JobSummary],
        search_jobs: Query[SearchJobsInput, JobSearchResults],
        create_job: Mutation[CreateJobInput, JobSummary],
        update_job_title: Mutation[UpdateJobTitleInput, JobSummary],
        set_job_status: Mutation[SetJobStatusInput, JobSummary],
        list_candidate_notes: Query[ListCandidateNotesInput, CandidateNotePage],
        create_candidate_note: Mutation[CreateCandidateNoteInput, CandidateNoteSummary],
        list_candidate_projects: Query[ListCandidateProjectsInput, CandidateProjectPage],
        add_candidate_project: Mutation[CandidateProjectInput, CandidateProfile],
        remove_candidate_project: Mutation[CandidateProjectInput, CandidateProfile],
        search_candidates: Query[SearchCandidatesInput, CandidateSearchResults],
        create_candidate: Mutation[CreateCandidateInput, CandidateProfile],
        add_candidate_tag: Mutation[CandidateTagInput, CandidateProfile],
        remove_candidate_tag: Mutation[CandidateTagInput, CandidateProfile],
        list_candidates: Query[ListCandidatesInput, CandidatePage],
        update_candidate: Mutation[UpdateCandidateInput, CandidateProfile],
        get_candidate: Query[GetCandidateInput, CandidateProfile],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_application_feedback is None or request_application_feedback is None or submit_application_feedback is None or list_interviews is None or get_interview is None or list_interview_schedules is None or get_interview_schedule is None or create_interview_schedule is None or cancel_interview_schedule is None or cancel_interview_event is None or list_applications is None or get_application is None or create_application is None or change_application_stage is None or transfer_application is None or set_application_source is None or delete_application is None or list_jobs is None or get_job is None or search_jobs is None or create_job is None or update_job_title is None or set_job_status is None or list_candidate_notes is None or create_candidate_note is None or list_candidate_projects is None or add_candidate_project is None or remove_candidate_project is None or search_candidates is None or create_candidate is None or add_candidate_tag is None or remove_candidate_tag is None or list_candidates is None or update_candidate is None or get_candidate is None:
            raise ValueError("Ashby connection provider and operations are required")
        if list_application_feedback.definition().operation != LIST_APPLICATION_FEEDBACK_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if request_application_feedback.definition().operation != REQUEST_APPLICATION_FEEDBACK_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if submit_application_feedback.definition().operation != SUBMIT_APPLICATION_FEEDBACK_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_interviews.definition().operation != LIST_INTERVIEWS_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if get_interview.definition().operation != GET_INTERVIEW_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_interview_schedules.definition().operation != LIST_INTERVIEW_SCHEDULES_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if get_interview_schedule.definition().operation != GET_INTERVIEW_SCHEDULE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if create_interview_schedule.definition().operation != CREATE_INTERVIEW_SCHEDULE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if cancel_interview_schedule.definition().operation != CANCEL_INTERVIEW_SCHEDULE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if cancel_interview_event.definition().operation != CANCEL_INTERVIEW_EVENT_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_applications.definition().operation != LIST_APPLICATIONS_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if get_application.definition().operation != GET_APPLICATION_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if create_application.definition().operation != CREATE_APPLICATION_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if change_application_stage.definition().operation != CHANGE_APPLICATION_STAGE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if transfer_application.definition().operation != TRANSFER_APPLICATION_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if set_application_source.definition().operation != SET_APPLICATION_SOURCE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if delete_application.definition().operation != DELETE_APPLICATION_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_jobs.definition().operation != LIST_JOBS_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if get_job.definition().operation != GET_JOB_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if search_jobs.definition().operation != SEARCH_JOBS_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if create_job.definition().operation != CREATE_JOB_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if update_job_title.definition().operation != UPDATE_JOB_TITLE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if set_job_status.definition().operation != SET_JOB_STATUS_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_candidate_notes.definition().operation != LIST_CANDIDATE_NOTES_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if create_candidate_note.definition().operation != CREATE_CANDIDATE_NOTE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_candidate_projects.definition().operation != LIST_CANDIDATE_PROJECTS_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if add_candidate_project.definition().operation != ADD_CANDIDATE_PROJECT_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if remove_candidate_project.definition().operation != REMOVE_CANDIDATE_PROJECT_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if search_candidates.definition().operation != SEARCH_CANDIDATES_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if create_candidate.definition().operation != CREATE_CANDIDATE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if add_candidate_tag.definition().operation != ADD_CANDIDATE_TAG_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if remove_candidate_tag.definition().operation != REMOVE_CANDIDATE_TAG_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_candidates.definition().operation != LIST_CANDIDATES_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if update_candidate.definition().operation != UPDATE_CANDIDATE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if get_candidate.definition().operation != GET_CANDIDATE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        self.reference = reference
        self._list_application_feedback = list_application_feedback
        self._request_application_feedback = request_application_feedback
        self._submit_application_feedback = submit_application_feedback
        self._list_interviews = list_interviews
        self._get_interview = get_interview
        self._list_interview_schedules = list_interview_schedules
        self._get_interview_schedule = get_interview_schedule
        self._create_interview_schedule = create_interview_schedule
        self._cancel_interview_schedule = cancel_interview_schedule
        self._cancel_interview_event = cancel_interview_event
        self._list_applications = list_applications
        self._get_application = get_application
        self._create_application = create_application
        self._change_application_stage = change_application_stage
        self._transfer_application = transfer_application
        self._set_application_source = set_application_source
        self._delete_application = delete_application
        self._list_jobs = list_jobs
        self._get_job = get_job
        self._search_jobs = search_jobs
        self._create_job = create_job
        self._update_job_title = update_job_title
        self._set_job_status = set_job_status
        self._list_candidate_notes = list_candidate_notes
        self._create_candidate_note = create_candidate_note
        self._list_candidate_projects = list_candidate_projects
        self._add_candidate_project = add_candidate_project
        self._remove_candidate_project = remove_candidate_project
        self._search_candidates = search_candidates
        self._create_candidate = create_candidate
        self._add_candidate_tag = add_candidate_tag
        self._remove_candidate_tag = remove_candidate_tag
        self._list_candidates = list_candidates
        self._update_candidate = update_candidate
        self._get_candidate = get_candidate
        self._client = client

    def list_application_feedback(self) -> Query[ListApplicationFeedbackInput, ApplicationFeedbackPage]:
        return self._list_application_feedback

    def request_application_feedback(self) -> Mutation[RequestApplicationFeedbackInput, FeedbackRequestReceipt]:
        return self._request_application_feedback

    def submit_application_feedback(self) -> Mutation[SubmitApplicationFeedbackInput, FeedbackSubmissionReceipt]:
        return self._submit_application_feedback

    def list_interviews(self) -> Query[ListInterviewsInput, InterviewPage]:
        return self._list_interviews

    def get_interview(self) -> Query[GetInterviewInput, InterviewSummary]:
        return self._get_interview

    def list_interview_schedules(self) -> Query[ListInterviewSchedulesInput, InterviewSchedulePage]:
        return self._list_interview_schedules

    def get_interview_schedule(self) -> Query[GetInterviewScheduleInput, InterviewScheduleSummary]:
        return self._get_interview_schedule

    def create_interview_schedule(self) -> Mutation[CreateInterviewScheduleInput, InterviewScheduleSummary]:
        return self._create_interview_schedule

    def cancel_interview_schedule(self) -> Mutation[CancelInterviewScheduleInput, InterviewScheduleSummary]:
        return self._cancel_interview_schedule

    def cancel_interview_event(self) -> Mutation[CancelInterviewEventInput, InterviewScheduleSummary]:
        return self._cancel_interview_event

    def list_applications(self) -> Query[ListApplicationsInput, ApplicationPage]:
        return self._list_applications

    def get_application(self) -> Query[GetApplicationInput, ApplicationSummary]:
        return self._get_application

    def create_application(self) -> Mutation[CreateApplicationInput, ApplicationSummary]:
        return self._create_application

    def change_application_stage(self) -> Mutation[ChangeApplicationStageInput, ApplicationSummary]:
        return self._change_application_stage

    def transfer_application(self) -> Mutation[TransferApplicationInput, ApplicationSummary]:
        return self._transfer_application

    def set_application_source(self) -> Mutation[SetApplicationSourceInput, ApplicationSummary]:
        return self._set_application_source

    def delete_application(self) -> Mutation[DeleteApplicationInput, DeletedApplication]:
        return self._delete_application

    def list_jobs(self) -> Query[ListJobsInput, JobPage]:
        return self._list_jobs

    def get_job(self) -> Query[GetJobInput, JobSummary]:
        return self._get_job

    def search_jobs(self) -> Query[SearchJobsInput, JobSearchResults]:
        return self._search_jobs

    def create_job(self) -> Mutation[CreateJobInput, JobSummary]:
        return self._create_job

    def update_job_title(self) -> Mutation[UpdateJobTitleInput, JobSummary]:
        return self._update_job_title

    def set_job_status(self) -> Mutation[SetJobStatusInput, JobSummary]:
        return self._set_job_status

    def list_candidate_notes(self) -> Query[ListCandidateNotesInput, CandidateNotePage]:
        return self._list_candidate_notes

    def create_candidate_note(self) -> Mutation[CreateCandidateNoteInput, CandidateNoteSummary]:
        return self._create_candidate_note

    def list_candidate_projects(self) -> Query[ListCandidateProjectsInput, CandidateProjectPage]:
        return self._list_candidate_projects

    def add_candidate_project(self) -> Mutation[CandidateProjectInput, CandidateProfile]:
        return self._add_candidate_project

    def remove_candidate_project(self) -> Mutation[CandidateProjectInput, CandidateProfile]:
        return self._remove_candidate_project

    def search_candidates(self) -> Query[SearchCandidatesInput, CandidateSearchResults]:
        return self._search_candidates

    def create_candidate(self) -> Mutation[CreateCandidateInput, CandidateProfile]:
        return self._create_candidate

    def add_candidate_tag(self) -> Mutation[CandidateTagInput, CandidateProfile]:
        return self._add_candidate_tag

    def remove_candidate_tag(self) -> Mutation[CandidateTagInput, CandidateProfile]:
        return self._remove_candidate_tag

    def list_candidates(self) -> Query[ListCandidatesInput, CandidatePage]:
        return self._list_candidates

    def update_candidate(self) -> Mutation[UpdateCandidateInput, CandidateProfile]:
        return self._update_candidate

    def get_candidate(self) -> Query[GetCandidateInput, CandidateProfile]:
        return self._get_candidate

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "ashby.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Ashby connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.ashby.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Ashby client is required")
    return Connection(reference, client.list_application_feedback(), client.request_application_feedback(), client.submit_application_feedback(), client.list_interviews(), client.get_interview(), client.list_interview_schedules(), client.get_interview_schedule(), client.create_interview_schedule(), client.cancel_interview_schedule(), client.cancel_interview_event(), client.list_applications(), client.get_application(), client.create_application(), client.change_application_stage(), client.transfer_application(), client.set_application_source(), client.delete_application(), client.list_jobs(), client.get_job(), client.search_jobs(), client.create_job(), client.update_job_title(), client.set_job_status(), client.list_candidate_notes(), client.create_candidate_note(), client.list_candidate_projects(), client.add_candidate_project(), client.remove_candidate_project(), client.search_candidates(), client.create_candidate(), client.add_candidate_tag(), client.remove_candidate_tag(), client.list_candidates(), client.update_candidate(), client.get_candidate(), client)

setattr(new_connection, '__module__', 'dex_connectors.ashby.connection')


def new_connection_with_operations(
    list_application_feedback: Query[ListApplicationFeedbackInput, ApplicationFeedbackPage],
    request_application_feedback: Mutation[RequestApplicationFeedbackInput, FeedbackRequestReceipt],
    submit_application_feedback: Mutation[SubmitApplicationFeedbackInput, FeedbackSubmissionReceipt],
    list_interviews: Query[ListInterviewsInput, InterviewPage],
    get_interview: Query[GetInterviewInput, InterviewSummary],
    list_interview_schedules: Query[ListInterviewSchedulesInput, InterviewSchedulePage],
    get_interview_schedule: Query[GetInterviewScheduleInput, InterviewScheduleSummary],
    create_interview_schedule: Mutation[CreateInterviewScheduleInput, InterviewScheduleSummary],
    cancel_interview_schedule: Mutation[CancelInterviewScheduleInput, InterviewScheduleSummary],
    cancel_interview_event: Mutation[CancelInterviewEventInput, InterviewScheduleSummary],
    list_applications: Query[ListApplicationsInput, ApplicationPage],
    get_application: Query[GetApplicationInput, ApplicationSummary],
    create_application: Mutation[CreateApplicationInput, ApplicationSummary],
    change_application_stage: Mutation[ChangeApplicationStageInput, ApplicationSummary],
    transfer_application: Mutation[TransferApplicationInput, ApplicationSummary],
    set_application_source: Mutation[SetApplicationSourceInput, ApplicationSummary],
    delete_application: Mutation[DeleteApplicationInput, DeletedApplication],
    list_jobs: Query[ListJobsInput, JobPage],
    get_job: Query[GetJobInput, JobSummary],
    search_jobs: Query[SearchJobsInput, JobSearchResults],
    create_job: Mutation[CreateJobInput, JobSummary],
    update_job_title: Mutation[UpdateJobTitleInput, JobSummary],
    set_job_status: Mutation[SetJobStatusInput, JobSummary],
    list_candidate_notes: Query[ListCandidateNotesInput, CandidateNotePage],
    create_candidate_note: Mutation[CreateCandidateNoteInput, CandidateNoteSummary],
    list_candidate_projects: Query[ListCandidateProjectsInput, CandidateProjectPage],
    add_candidate_project: Mutation[CandidateProjectInput, CandidateProfile],
    remove_candidate_project: Mutation[CandidateProjectInput, CandidateProfile],
    search_candidates: Query[SearchCandidatesInput, CandidateSearchResults],
    create_candidate: Mutation[CreateCandidateInput, CandidateProfile],
    add_candidate_tag: Mutation[CandidateTagInput, CandidateProfile],
    remove_candidate_tag: Mutation[CandidateTagInput, CandidateProfile],
    list_candidates: Query[ListCandidatesInput, CandidatePage],
    update_candidate: Mutation[UpdateCandidateInput, CandidateProfile],
    get_candidate: Query[GetCandidateInput, CandidateProfile],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_application_feedback, request_application_feedback, submit_application_feedback, list_interviews, get_interview, list_interview_schedules, get_interview_schedule, create_interview_schedule, cancel_interview_schedule, cancel_interview_event, list_applications, get_application, create_application, change_application_stage, transfer_application, set_application_source, delete_application, list_jobs, get_job, search_jobs, create_job, update_job_title, set_job_status, list_candidate_notes, create_candidate_note, list_candidate_projects, add_candidate_project, remove_candidate_project, search_candidates, create_candidate, add_candidate_tag, remove_candidate_tag, list_candidates, update_candidate, get_candidate)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.ashby.connection')


class CredentialMaterialError(ValueError):
    "Stored Ashby credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Ashby stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Ashby stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Ashby credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Ashby credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Ashby connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Ashby project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Ashby project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.ashby.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Ashby configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Ashby configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Ashby configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Ashby configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
