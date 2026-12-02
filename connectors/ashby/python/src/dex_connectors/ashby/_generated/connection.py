# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_APPLICATION_DEFINITION, GET_CANDIDATE_DEFINITION, GET_INTERVIEW_DEFINITION, GET_INTERVIEW_SCHEDULE_DEFINITION, GET_JOB_DEFINITION, LIST_APPLICATIONS_DEFINITION, LIST_APPLICATION_FEEDBACK_DEFINITION, LIST_CANDIDATES_DEFINITION, LIST_CANDIDATE_NOTES_DEFINITION, LIST_CANDIDATE_PROJECTS_DEFINITION, LIST_INTERVIEWS_DEFINITION, LIST_INTERVIEW_SCHEDULES_DEFINITION, LIST_JOBS_DEFINITION, SEARCH_CANDIDATES_DEFINITION, SEARCH_JOBS_DEFINITION
from ..models import ApplicationFeedbackPage, ApplicationPage, ApplicationSummary, CandidateNotePage, CandidatePage, CandidateProfile, CandidateProjectPage, CandidateSearchResults, GetApplicationInput, GetCandidateInput, GetInterviewInput, GetInterviewScheduleInput, GetJobInput, InterviewPage, InterviewSchedulePage, InterviewScheduleSummary, InterviewSummary, JobPage, JobSearchResults, JobSummary, ListApplicationFeedbackInput, ListApplicationsInput, ListCandidateNotesInput, ListCandidateProjectsInput, ListCandidatesInput, ListInterviewSchedulesInput, ListInterviewsInput, ListJobsInput, SearchCandidatesInput, SearchJobsInput

class Connection:

    __slots__ = ('_list_application_feedback', '_list_interviews', '_get_interview', '_list_interview_schedules', '_get_interview_schedule', '_list_applications', '_get_application', '_list_jobs', '_get_job', '_search_jobs', '_list_candidate_notes', '_list_candidate_projects', '_search_candidates', '_list_candidates', '_get_candidate', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_application_feedback: Query[ListApplicationFeedbackInput, ApplicationFeedbackPage],
        list_interviews: Query[ListInterviewsInput, InterviewPage],
        get_interview: Query[GetInterviewInput, InterviewSummary],
        list_interview_schedules: Query[ListInterviewSchedulesInput, InterviewSchedulePage],
        get_interview_schedule: Query[GetInterviewScheduleInput, InterviewScheduleSummary],
        list_applications: Query[ListApplicationsInput, ApplicationPage],
        get_application: Query[GetApplicationInput, ApplicationSummary],
        list_jobs: Query[ListJobsInput, JobPage],
        get_job: Query[GetJobInput, JobSummary],
        search_jobs: Query[SearchJobsInput, JobSearchResults],
        list_candidate_notes: Query[ListCandidateNotesInput, CandidateNotePage],
        list_candidate_projects: Query[ListCandidateProjectsInput, CandidateProjectPage],
        search_candidates: Query[SearchCandidatesInput, CandidateSearchResults],
        list_candidates: Query[ListCandidatesInput, CandidatePage],
        get_candidate: Query[GetCandidateInput, CandidateProfile],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_application_feedback is None or list_interviews is None or get_interview is None or list_interview_schedules is None or get_interview_schedule is None or list_applications is None or get_application is None or list_jobs is None or get_job is None or search_jobs is None or list_candidate_notes is None or list_candidate_projects is None or search_candidates is None or list_candidates is None or get_candidate is None:
            raise ValueError("Ashby connection provider and operations are required")
        if list_application_feedback.definition().operation != LIST_APPLICATION_FEEDBACK_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_interviews.definition().operation != LIST_INTERVIEWS_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if get_interview.definition().operation != GET_INTERVIEW_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_interview_schedules.definition().operation != LIST_INTERVIEW_SCHEDULES_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if get_interview_schedule.definition().operation != GET_INTERVIEW_SCHEDULE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_applications.definition().operation != LIST_APPLICATIONS_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if get_application.definition().operation != GET_APPLICATION_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_jobs.definition().operation != LIST_JOBS_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if get_job.definition().operation != GET_JOB_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if search_jobs.definition().operation != SEARCH_JOBS_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_candidate_notes.definition().operation != LIST_CANDIDATE_NOTES_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_candidate_projects.definition().operation != LIST_CANDIDATE_PROJECTS_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if search_candidates.definition().operation != SEARCH_CANDIDATES_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if list_candidates.definition().operation != LIST_CANDIDATES_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        if get_candidate.definition().operation != GET_CANDIDATE_DEFINITION.operation:
            raise ValueError("Ashby connection operation identity differs")
        self.reference = reference
        self._list_application_feedback = list_application_feedback
        self._list_interviews = list_interviews
        self._get_interview = get_interview
        self._list_interview_schedules = list_interview_schedules
        self._get_interview_schedule = get_interview_schedule
        self._list_applications = list_applications
        self._get_application = get_application
        self._list_jobs = list_jobs
        self._get_job = get_job
        self._search_jobs = search_jobs
        self._list_candidate_notes = list_candidate_notes
        self._list_candidate_projects = list_candidate_projects
        self._search_candidates = search_candidates
        self._list_candidates = list_candidates
        self._get_candidate = get_candidate
        self._client = client

    def list_application_feedback(self) -> Query[ListApplicationFeedbackInput, ApplicationFeedbackPage]:
        return self._list_application_feedback

    def list_interviews(self) -> Query[ListInterviewsInput, InterviewPage]:
        return self._list_interviews

    def get_interview(self) -> Query[GetInterviewInput, InterviewSummary]:
        return self._get_interview

    def list_interview_schedules(self) -> Query[ListInterviewSchedulesInput, InterviewSchedulePage]:
        return self._list_interview_schedules

    def get_interview_schedule(self) -> Query[GetInterviewScheduleInput, InterviewScheduleSummary]:
        return self._get_interview_schedule

    def list_applications(self) -> Query[ListApplicationsInput, ApplicationPage]:
        return self._list_applications

    def get_application(self) -> Query[GetApplicationInput, ApplicationSummary]:
        return self._get_application

    def list_jobs(self) -> Query[ListJobsInput, JobPage]:
        return self._list_jobs

    def get_job(self) -> Query[GetJobInput, JobSummary]:
        return self._get_job

    def search_jobs(self) -> Query[SearchJobsInput, JobSearchResults]:
        return self._search_jobs

    def list_candidate_notes(self) -> Query[ListCandidateNotesInput, CandidateNotePage]:
        return self._list_candidate_notes

    def list_candidate_projects(self) -> Query[ListCandidateProjectsInput, CandidateProjectPage]:
        return self._list_candidate_projects

    def search_candidates(self) -> Query[SearchCandidatesInput, CandidateSearchResults]:
        return self._search_candidates

    def list_candidates(self) -> Query[ListCandidatesInput, CandidatePage]:
        return self._list_candidates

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
    return Connection(reference, client.list_application_feedback(), client.list_interviews(), client.get_interview(), client.list_interview_schedules(), client.get_interview_schedule(), client.list_applications(), client.get_application(), client.list_jobs(), client.get_job(), client.search_jobs(), client.list_candidate_notes(), client.list_candidate_projects(), client.search_candidates(), client.list_candidates(), client.get_candidate(), client)

setattr(new_connection, '__module__', 'dex_connectors.ashby.connection')


def new_connection_with_operations(
    list_application_feedback: Query[ListApplicationFeedbackInput, ApplicationFeedbackPage],
    list_interviews: Query[ListInterviewsInput, InterviewPage],
    get_interview: Query[GetInterviewInput, InterviewSummary],
    list_interview_schedules: Query[ListInterviewSchedulesInput, InterviewSchedulePage],
    get_interview_schedule: Query[GetInterviewScheduleInput, InterviewScheduleSummary],
    list_applications: Query[ListApplicationsInput, ApplicationPage],
    get_application: Query[GetApplicationInput, ApplicationSummary],
    list_jobs: Query[ListJobsInput, JobPage],
    get_job: Query[GetJobInput, JobSummary],
    search_jobs: Query[SearchJobsInput, JobSearchResults],
    list_candidate_notes: Query[ListCandidateNotesInput, CandidateNotePage],
    list_candidate_projects: Query[ListCandidateProjectsInput, CandidateProjectPage],
    search_candidates: Query[SearchCandidatesInput, CandidateSearchResults],
    list_candidates: Query[ListCandidatesInput, CandidatePage],
    get_candidate: Query[GetCandidateInput, CandidateProfile],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_application_feedback, list_interviews, get_interview, list_interview_schedules, get_interview_schedule, list_applications, get_application, list_jobs, get_job, search_jobs, list_candidate_notes, list_candidate_projects, search_candidates, list_candidates, get_candidate)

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
