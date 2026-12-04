# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListApplicationFeedbackInput selects feedback for an application.
@dataclass(frozen=True, slots=True)
class ListApplicationFeedbackInput:
    # ApplicationID is the application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})
    # Cursor is the opaque Ashby continuation cursor; blank starts the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit caps the page at 100 submissions; zero uses Ashby's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListApplicationFeedbackInput, '__module__', 'dex_connectors.ashby.models')


# ApplicationFeedbackSummary exposes feedback identity without answers or users.
@dataclass(frozen=True, slots=True)
class ApplicationFeedbackSummary:
    # ID is the Ashby feedback UUID.
    id: str = ''
    # ApplicationID is the associated application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})
    # InterviewID is the associated interview definition UUID.
    interview_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewId'})
    # InterviewEventID is the scheduled event UUID.
    interview_event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewEventId'})
    # SubmittedAt is the Ashby submission timestamp.
    submitted_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'submittedAt'})


setattr(ApplicationFeedbackSummary, '__module__', 'dex_connectors.ashby.models')


# ApplicationFeedbackPage contains submission identities and continuation state.
@dataclass(frozen=True, slots=True)
class ApplicationFeedbackPage:
    # Feedback excludes answers, users, and form definitions.
    feedback: tuple[ApplicationFeedbackSummary, ...] = ()
    # NextCursor is passed to the next request when MoreDataAvailable is true.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})
    # MoreDataAvailable reports whether another page exists.
    more_data_available: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'moreDataAvailable'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'feedback', _replace_nil_slices(self.feedback, 1))


ApplicationFeedbackPage.__annotations__['feedback'] = tuple[ApplicationFeedbackSummary, ...] | None
ApplicationFeedbackPage.__dataclass_fields__['feedback'].type = tuple[ApplicationFeedbackSummary, ...] | None
setattr(ApplicationFeedbackPage, '__module__', 'dex_connectors.ashby.models')


# RequestApplicationFeedbackInput asks one Ashby user for feedback on an application.
@dataclass(frozen=True, slots=True)
class RequestApplicationFeedbackInput:
    # ApplicationID is the application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})
    # InterviewID is the interview definition UUID.
    interview_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewId'})
    # InterviewerUserID is the Ashby user UUID receiving the request.
    interviewer_user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewerUserId'})


setattr(RequestApplicationFeedbackInput, '__module__', 'dex_connectors.ashby.models')


# FeedbackRequestReceipt identifies the feedback request's interview event.
@dataclass(frozen=True, slots=True)
class FeedbackRequestReceipt:
    # ApplicationID is the application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})
    # InterviewEventID is the new event UUID.
    interview_event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewEventId'})
    # InterviewerUserID is the requested user's UUID.
    interviewer_user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewerUserId'})


setattr(FeedbackRequestReceipt, '__module__', 'dex_connectors.ashby.models')


# FeedbackFieldSubmission supplies one answer using the Ashby form's field path.
@dataclass(frozen=True, slots=True)
class FeedbackFieldSubmission:
    # Path is the exact field path from feedbackFormDefinition.info.
    path: str = ''
    # Value is JSON in the field's declared type; omit secrets.
    value: Any = None


setattr(FeedbackFieldSubmission, '__module__', 'dex_connectors.ashby.models')


# SubmitApplicationFeedbackInput replaces feedback for one interviewer and event.
@dataclass(frozen=True, slots=True)
class SubmitApplicationFeedbackInput:
    # ApplicationID is the application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})
    # FormDefinitionID is the interview's assigned feedback form UUID.
    form_definition_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'formDefinitionId'})
    # UserID is the interviewer UUID credited with the feedback.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userId'})
    # InterviewEventID is the event UUID; its presence makes repeat submissions replace existing feedback.
    interview_event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewEventId'})
    # FieldSubmissions are answers keyed by form field paths.
    field_submissions: tuple[FeedbackFieldSubmission, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'fieldSubmissions'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'field_submissions', _replace_nil_slices(self.field_submissions, 1))


SubmitApplicationFeedbackInput.__annotations__['field_submissions'] = tuple[FeedbackFieldSubmission, ...] | None
SubmitApplicationFeedbackInput.__dataclass_fields__['field_submissions'].type = tuple[FeedbackFieldSubmission, ...] | None
setattr(SubmitApplicationFeedbackInput, '__module__', 'dex_connectors.ashby.models')


# FeedbackSubmissionReceipt identifies the submitted form without exposing answers.
@dataclass(frozen=True, slots=True)
class FeedbackSubmissionReceipt:
    # SubmissionID is the submitted form instance UUID.
    submission_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'submissionId'})


setattr(FeedbackSubmissionReceipt, '__module__', 'dex_connectors.ashby.models')


# ListInterviewsInput selects a bounded interview page.
@dataclass(frozen=True, slots=True)
class ListInterviewsInput:
    # Cursor is an opaque Ashby page cursor; blank starts the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit caps the page at 100 interviews; zero uses Ashby's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListInterviewsInput, '__module__', 'dex_connectors.ashby.models')


# InterviewSummary exposes a reusable interview's identity and type.
@dataclass(frozen=True, slots=True)
class InterviewSummary:
    # ID is the Ashby interview UUID.
    id: str = ''
    # Title is the interview's internal title.
    title: str = ''
    # Type distinguishes interviews, assessments, take-homes, and debriefs.
    type: str = ''
    # JobID is the associated job UUID for local interviews; blank means shared.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId', 'dex_json_omit_default': True})


setattr(InterviewSummary, '__module__', 'dex_connectors.ashby.models')


# InterviewPage contains interview identities and continuation information.
@dataclass(frozen=True, slots=True)
class InterviewPage:
    # Interviews omits instructions and feedback form content.
    interviews: tuple[InterviewSummary, ...] = ()
    # NextCursor is passed to the next request when MoreDataAvailable is true.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})
    # MoreDataAvailable reports whether another page exists.
    more_data_available: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'moreDataAvailable'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'interviews', _replace_nil_slices(self.interviews, 1))


InterviewPage.__annotations__['interviews'] = tuple[InterviewSummary, ...] | None
InterviewPage.__dataclass_fields__['interviews'].type = tuple[InterviewSummary, ...] | None
setattr(InterviewPage, '__module__', 'dex_connectors.ashby.models')


# GetInterviewInput identifies one interview definition.
@dataclass(frozen=True, slots=True)
class GetInterviewInput:
    # InterviewID is the non-secret Ashby interview UUID.
    interview_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewId'})


setattr(GetInterviewInput, '__module__', 'dex_connectors.ashby.models')


# ListInterviewSchedulesInput selects schedules for one application.
@dataclass(frozen=True, slots=True)
class ListInterviewSchedulesInput:
    # ApplicationID is the application UUID to filter by.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})
    # Cursor is an opaque Ashby page cursor; blank starts the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit caps a page at 100 schedules; zero uses Ashby's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListInterviewSchedulesInput, '__module__', 'dex_connectors.ashby.models')


# InterviewScheduleSummary exposes schedule state without interviewer details.
@dataclass(frozen=True, slots=True)
class InterviewScheduleSummary:
    # ID is the Ashby schedule UUID.
    id: str = ''
    # ApplicationID is the associated application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})
    # InterviewStageID is the application stage for this schedule.
    interview_stage_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewStageId'})
    # Status is Ashby's current schedule status.
    status: str = ''
    # CreatedAt is the schedule creation timestamp.
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAt'})
    # UpdatedAt is the schedule update timestamp.
    updated_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'updatedAt'})


setattr(InterviewScheduleSummary, '__module__', 'dex_connectors.ashby.models')


# InterviewSchedulePage contains schedules and continuation information.
@dataclass(frozen=True, slots=True)
class InterviewSchedulePage:
    # Schedules omits meeting links and interviewer details.
    schedules: tuple[InterviewScheduleSummary, ...] = ()
    # NextCursor is passed to the next request when MoreDataAvailable is true.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})
    # MoreDataAvailable reports whether another page exists.
    more_data_available: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'moreDataAvailable'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'schedules', _replace_nil_slices(self.schedules, 1))


InterviewSchedulePage.__annotations__['schedules'] = tuple[InterviewScheduleSummary, ...] | None
InterviewSchedulePage.__dataclass_fields__['schedules'].type = tuple[InterviewScheduleSummary, ...] | None
setattr(InterviewSchedulePage, '__module__', 'dex_connectors.ashby.models')


# GetInterviewScheduleInput identifies one schedule.
@dataclass(frozen=True, slots=True)
class GetInterviewScheduleInput:
    # InterviewScheduleID is the non-secret Ashby schedule UUID.
    interview_schedule_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewScheduleId'})


setattr(GetInterviewScheduleInput, '__module__', 'dex_connectors.ashby.models')


# InterviewScheduleInterviewer identifies an Ashby user by email.
@dataclass(frozen=True, slots=True)
class InterviewScheduleInterviewer:
    # Email is the interviewer's Ashby account email address.
    email: str = ''
    # FeedbackRequired indicates whether this interviewer must submit feedback.
    feedback_required: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'feedbackRequired', 'dex_json_omit_default': True})


setattr(InterviewScheduleInterviewer, '__module__', 'dex_connectors.ashby.models')


# InterviewScheduleEvent supplies a time range and interviewers.
@dataclass(frozen=True, slots=True)
class InterviewScheduleEvent:
    # StartTime is an RFC3339 timestamp.
    start_time: str = _dataclass_field(default='', metadata={'dex_json_name': 'startTime'})
    # EndTime is an RFC3339 timestamp after StartTime.
    end_time: str = _dataclass_field(default='', metadata={'dex_json_name': 'endTime'})
    # Interviewers are Ashby users who receive this interview.
    interviewers: tuple[InterviewScheduleInterviewer, ...] = ()
    # InterviewID selects an interview definition; blank uses Ashby's default.
    interview_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewId', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'interviewers', _replace_nil_slices(self.interviewers, 1))


InterviewScheduleEvent.__annotations__['interviewers'] = tuple[InterviewScheduleInterviewer, ...] | None
InterviewScheduleEvent.__dataclass_fields__['interviewers'].type = tuple[InterviewScheduleInterviewer, ...] | None
setattr(InterviewScheduleEvent, '__module__', 'dex_connectors.ashby.models')


# CreateInterviewScheduleInput creates a schedule for one application.
@dataclass(frozen=True, slots=True)
class CreateInterviewScheduleInput:
    # ApplicationID is the application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})
    # InterviewEvents contains one to ten scheduled events.
    interview_events: tuple[InterviewScheduleEvent, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'interviewEvents'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'interview_events', _replace_nil_slices(self.interview_events, 1))


CreateInterviewScheduleInput.__annotations__['interview_events'] = tuple[InterviewScheduleEvent, ...] | None
CreateInterviewScheduleInput.__dataclass_fields__['interview_events'].type = tuple[InterviewScheduleEvent, ...] | None
setattr(CreateInterviewScheduleInput, '__module__', 'dex_connectors.ashby.models')


# CancelInterviewScheduleInput identifies a schedule to cancel.
@dataclass(frozen=True, slots=True)
class CancelInterviewScheduleInput:
    # InterviewScheduleID is the schedule UUID.
    interview_schedule_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewScheduleId'})


setattr(CancelInterviewScheduleInput, '__module__', 'dex_connectors.ashby.models')


# CancelInterviewEventInput identifies one event on an API-created schedule.
@dataclass(frozen=True, slots=True)
class CancelInterviewEventInput:
    # InterviewScheduleID is the schedule UUID.
    interview_schedule_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewScheduleId'})
    # InterviewEventID is the event UUID to cancel.
    interview_event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewEventId'})


setattr(CancelInterviewEventInput, '__module__', 'dex_connectors.ashby.models')


# ListApplicationsInput selects one bounded application page.
@dataclass(frozen=True, slots=True)
class ListApplicationsInput:
    # Cursor is an opaque Ashby page cursor; blank starts the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit caps a page at 100 applications; zero uses Ashby's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListApplicationsInput, '__module__', 'dex_connectors.ashby.models')


# ApplicationSummary exposes only an application's IDs, status, and timestamps.
@dataclass(frozen=True, slots=True)
class ApplicationSummary:
    # ID is the Ashby application UUID.
    id: str = ''
    # CandidateID is the associated candidate UUID.
    candidate_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'candidateId'})
    # JobID is the associated job UUID.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})
    # InterviewStageID is the current interview stage UUID.
    interview_stage_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewStageId'})
    # Status is Lead, Active, Archived, or Hired.
    status: str = ''
    # CreatedAt is the application creation timestamp.
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAt'})
    # UpdatedAt is the application update timestamp.
    updated_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'updatedAt'})


setattr(ApplicationSummary, '__module__', 'dex_connectors.ashby.models')


# ApplicationPage contains a bounded page and its continuation cursor.
@dataclass(frozen=True, slots=True)
class ApplicationPage:
    # Applications omits candidate contact details and form submissions.
    applications: tuple[ApplicationSummary, ...] = ()
    # NextCursor is passed to the next request when MoreDataAvailable is true.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})
    # MoreDataAvailable reports whether another page exists.
    more_data_available: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'moreDataAvailable'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'applications', _replace_nil_slices(self.applications, 1))


ApplicationPage.__annotations__['applications'] = tuple[ApplicationSummary, ...] | None
ApplicationPage.__dataclass_fields__['applications'].type = tuple[ApplicationSummary, ...] | None
setattr(ApplicationPage, '__module__', 'dex_connectors.ashby.models')


# GetApplicationInput identifies one application.
@dataclass(frozen=True, slots=True)
class GetApplicationInput:
    # ApplicationID is a non-secret Ashby application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})


setattr(GetApplicationInput, '__module__', 'dex_connectors.ashby.models')


# CreateApplicationInput considers an existing candidate for an existing job.
@dataclass(frozen=True, slots=True)
class CreateApplicationInput:
    # CandidateID is the Ashby candidate UUID.
    candidate_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'candidateId'})
    # JobID is the Ashby job UUID.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})


setattr(CreateApplicationInput, '__module__', 'dex_connectors.ashby.models')


# ChangeApplicationStageInput selects one interview stage without an archive email.
@dataclass(frozen=True, slots=True)
class ChangeApplicationStageInput:
    # ApplicationID is the Ashby application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})
    # InterviewStageID is the target stage UUID.
    interview_stage_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewStageId'})
    # ArchiveReasonID is required by Ashby when the target is an Archived stage.
    archive_reason_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'archiveReasonId', 'dex_json_omit_default': True})


setattr(ChangeApplicationStageInput, '__module__', 'dex_connectors.ashby.models')


# TransferApplicationInput selects an absolute target job, plan, and stage.
@dataclass(frozen=True, slots=True)
class TransferApplicationInput:
    # ApplicationID is the existing application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})
    # JobID is the target job UUID.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})
    # InterviewPlanID is the target job's interview plan UUID.
    interview_plan_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewPlanId'})
    # InterviewStageID is a stage UUID in the target plan.
    interview_stage_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'interviewStageId'})


setattr(TransferApplicationInput, '__module__', 'dex_connectors.ashby.models')


# SetApplicationSourceInput selects a source UUID for an application.
@dataclass(frozen=True, slots=True)
class SetApplicationSourceInput:
    # ApplicationID is the application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})
    # SourceID is the selected Ashby source UUID.
    source_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceId'})


setattr(SetApplicationSourceInput, '__module__', 'dex_connectors.ashby.models')


# DeleteApplicationInput identifies an application to remove.
@dataclass(frozen=True, slots=True)
class DeleteApplicationInput:
    # ApplicationID is the Ashby application UUID.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})


setattr(DeleteApplicationInput, '__module__', 'dex_connectors.ashby.models')


# DeletedApplication identifies the removed application.
@dataclass(frozen=True, slots=True)
class DeletedApplication:
    # ApplicationID is the UUID Ashby reports as deleted.
    application_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'applicationId'})


setattr(DeletedApplication, '__module__', 'dex_connectors.ashby.models')


# ListJobsInput selects one bounded page of jobs.
@dataclass(frozen=True, slots=True)
class ListJobsInput:
    # Cursor is an opaque Ashby page cursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit caps a page at 100 jobs; zero uses the provider default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListJobsInput, '__module__', 'dex_connectors.ashby.models')


# JobSummary exposes the job identity, title, status, and timestamps only.
@dataclass(frozen=True, slots=True)
class JobSummary:
    # ID is Ashby's job UUID.
    id: str = ''
    # Title is the job's display title.
    title: str = ''
    # Status is Draft, Open, Closed, or Archived.
    status: str = ''
    # CreatedAt is Ashby's UTC creation timestamp.
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAt'})
    # UpdatedAt is Ashby's UTC update timestamp.
    updated_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'updatedAt'})


setattr(JobSummary, '__module__', 'dex_connectors.ashby.models')


# JobPage carries job identities and an optional next cursor.
@dataclass(frozen=True, slots=True)
class JobPage:
    # Jobs contains only job identity fields.
    jobs: tuple[JobSummary, ...] = ()
    # NextCursor is passed to the next request when MoreDataAvailable is true.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})
    # MoreDataAvailable reports whether another page exists.
    more_data_available: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'moreDataAvailable'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'jobs', _replace_nil_slices(self.jobs, 1))


JobPage.__annotations__['jobs'] = tuple[JobSummary, ...] | None
JobPage.__dataclass_fields__['jobs'].type = tuple[JobSummary, ...] | None
setattr(JobPage, '__module__', 'dex_connectors.ashby.models')


# GetJobInput identifies the job to inspect.
@dataclass(frozen=True, slots=True)
class GetJobInput:
    # JobID is the non-secret Ashby job UUID.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})


setattr(GetJobInput, '__module__', 'dex_connectors.ashby.models')


# SearchJobsInput selects matching jobs by title, requisition ID, or both.
@dataclass(frozen=True, slots=True)
class SearchJobsInput:
    # Title is a title or substring, up to 512 bytes.
    title: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # RequisitionID is an optional custom requisition ID or substring, up to 256 bytes.
    requisition_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'requisitionId', 'dex_json_omit_default': True})
    # Limit caps the search at 100 jobs; zero uses the provider default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(SearchJobsInput, '__module__', 'dex_connectors.ashby.models')


# JobSearchResults contains matching job identities.
@dataclass(frozen=True, slots=True)
class JobSearchResults:
    # Jobs omits hiring-team and compensation details.
    jobs: tuple[JobSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'jobs', _replace_nil_slices(self.jobs, 1))


JobSearchResults.__annotations__['jobs'] = tuple[JobSummary, ...] | None
JobSearchResults.__dataclass_fields__['jobs'].type = tuple[JobSummary, ...] | None
setattr(JobSearchResults, '__module__', 'dex_connectors.ashby.models')


# CreateJobInput supplies Ashby's required job title, team, and location.
@dataclass(frozen=True, slots=True)
class CreateJobInput:
    # Title is the complete job title, up to 512 bytes.
    title: str = ''
    # TeamID is the Ashby team or department UUID.
    team_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'teamId'})
    # LocationID is the Ashby location UUID.
    location_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'locationId'})


setattr(CreateJobInput, '__module__', 'dex_connectors.ashby.models')


# UpdateJobTitleInput replaces a job title with one absolute value.
@dataclass(frozen=True, slots=True)
class UpdateJobTitleInput:
    # JobID is the non-secret Ashby job UUID.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})
    # Title is the complete new title, up to 512 bytes.
    title: str = ''


setattr(UpdateJobTitleInput, '__module__', 'dex_connectors.ashby.models')


# SetJobStatusInput selects one absolute job status.
@dataclass(frozen=True, slots=True)
class SetJobStatusInput:
    # JobID is the non-secret Ashby job UUID.
    job_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'jobId'})
    # Status is Draft, Open, Closed, or Archived.
    status: str = ''
    # CloseReasonID is an optional close-reason UUID, valid only for Closed.
    close_reason_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'closeReasonId', 'dex_json_omit_default': True})


setattr(SetJobStatusInput, '__module__', 'dex_connectors.ashby.models')


# ListCandidateNotesInput selects one page of a candidate's notes.
@dataclass(frozen=True, slots=True)
class ListCandidateNotesInput:
    # CandidateID is the non-secret UUID of the candidate whose notes are listed.
    candidate_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'candidateId'})
    # Cursor is Ashby's opaque pagination cursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit caps the page at 100 notes; zero uses Ashby's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListCandidateNotesInput, '__module__', 'dex_connectors.ashby.models')


# CandidateNoteSummary identifies a note without its content or author.
@dataclass(frozen=True, slots=True)
class CandidateNoteSummary:
    # ID is the note's UUID.
    id: str = ''
    # CreatedAt is Ashby's creation timestamp in UTC.
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAt'})
    # IsPrivate reports whether Ashby marks the note private.
    is_private: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isPrivate'})


setattr(CandidateNoteSummary, '__module__', 'dex_connectors.ashby.models')


# CandidateNotePage is a bounded page with the next cursor when present.
@dataclass(frozen=True, slots=True)
class CandidateNotePage:
    # Notes are the candidate's associated note identities.
    notes: tuple[CandidateNoteSummary, ...] = ()
    # NextCursor is passed to the next call when MoreDataAvailable is true.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})
    # MoreDataAvailable reports whether another page exists.
    more_data_available: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'moreDataAvailable'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'notes', _replace_nil_slices(self.notes, 1))


CandidateNotePage.__annotations__['notes'] = tuple[CandidateNoteSummary, ...] | None
CandidateNotePage.__dataclass_fields__['notes'].type = tuple[CandidateNoteSummary, ...] | None
setattr(CandidateNotePage, '__module__', 'dex_connectors.ashby.models')


# CreateCandidateNoteInput supplies a candidate ID and plaintext note.
@dataclass(frozen=True, slots=True)
class CreateCandidateNoteInput:
    # CandidateID is the non-secret UUID of the candidate.
    candidate_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'candidateId'})
    # Note is plaintext content, up to 8192 bytes; do not include secrets.
    note: str = ''


setattr(CreateCandidateNoteInput, '__module__', 'dex_connectors.ashby.models')


# ListCandidateProjectsInput selects one page of a candidate's projects.
@dataclass(frozen=True, slots=True)
class ListCandidateProjectsInput:
    # CandidateID is the non-secret UUID of the candidate whose projects are listed.
    candidate_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'candidateId'})
    # Cursor is Ashby's opaque pagination cursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit caps the page at 100 projects; zero uses Ashby's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListCandidateProjectsInput, '__module__', 'dex_connectors.ashby.models')


# CandidateProjectSummary identifies a project without its description or members.
@dataclass(frozen=True, slots=True)
class CandidateProjectSummary:
    # ID is the project's UUID.
    id: str = ''
    # Title is the project's name.
    title: str = ''
    # CreatedAt is Ashby's creation timestamp in UTC.
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAt'})
    # IsArchived reports whether the project is archived.
    is_archived: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isArchived'})


setattr(CandidateProjectSummary, '__module__', 'dex_connectors.ashby.models')


# CandidateProjectPage is a bounded page with the next cursor when present.
@dataclass(frozen=True, slots=True)
class CandidateProjectPage:
    # Projects are the candidate's associated project identities.
    projects: tuple[CandidateProjectSummary, ...] = ()
    # NextCursor is passed to the next call when MoreDataAvailable is true.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})
    # MoreDataAvailable reports whether another page exists.
    more_data_available: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'moreDataAvailable'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'projects', _replace_nil_slices(self.projects, 1))


CandidateProjectPage.__annotations__['projects'] = tuple[CandidateProjectSummary, ...] | None
CandidateProjectPage.__dataclass_fields__['projects'].type = tuple[CandidateProjectSummary, ...] | None
setattr(CandidateProjectPage, '__module__', 'dex_connectors.ashby.models')


# CandidateProjectInput identifies the candidate and existing project to associate or disassociate.
@dataclass(frozen=True, slots=True)
class CandidateProjectInput:
    # CandidateID is the candidate UUID from Ashby Candidates or candidate.list.
    candidate_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'candidateId'})
    # ProjectID is the non-secret UUID of an existing Ashby candidate project.
    project_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'projectId'})


setattr(CandidateProjectInput, '__module__', 'dex_connectors.ashby.models')


# CandidateProfile excludes email, phone, files, and custom fields.
@dataclass(frozen=True, slots=True)
class CandidateProfile:
    # ID is the Ashby candidate UUID.
    id: str = ''
    # Name is the candidate display name.
    name: str = ''
    # CreatedAt is Ashby's creation timestamp.
    created_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'createdAt'})
    # UpdatedAt is Ashby's update timestamp.
    updated_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'updatedAt'})


setattr(CandidateProfile, '__module__', 'dex_connectors.ashby.models')


# SearchCandidatesInput selects candidate matches by name, email, or both.
@dataclass(frozen=True, slots=True)
class SearchCandidatesInput:
    # Name is an optional candidate name, up to 512 bytes; one of Name or Email is required.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Email is an optional complete email address, up to 320 bytes.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit caps the response at 100 candidates; zero uses Ashby's default of 100.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(SearchCandidatesInput, '__module__', 'dex_connectors.ashby.models')


# CandidateSearchResults contains identity-only search matches.
@dataclass(frozen=True, slots=True)
class CandidateSearchResults:
    # Candidates omits contact details and all other sensitive profile fields.
    candidates: tuple[CandidateProfile, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'candidates', _replace_nil_slices(self.candidates, 1))


CandidateSearchResults.__annotations__['candidates'] = tuple[CandidateProfile, ...] | None
CandidateSearchResults.__dataclass_fields__['candidates'].type = tuple[CandidateProfile, ...] | None
setattr(CandidateSearchResults, '__module__', 'dex_connectors.ashby.models')


# CreateCandidateInput supplies the candidate's complete display name.
@dataclass(frozen=True, slots=True)
class CreateCandidateInput:
    # Name is the first and last name, up to 512 bytes; blank is invalid.
    name: str = ''


setattr(CreateCandidateInput, '__module__', 'dex_connectors.ashby.models')


# CandidateTagInput identifies the candidate and existing tag to associate or disassociate.
@dataclass(frozen=True, slots=True)
class CandidateTagInput:
    # CandidateID is the candidate UUID from Ashby Candidates or candidate.list.
    candidate_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'candidateId'})
    # TagID is the non-secret UUID of an existing Ashby candidate tag.
    tag_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'tagId'})


setattr(CandidateTagInput, '__module__', 'dex_connectors.ashby.models')


# ListCandidatesInput selects one page of Ashby candidates.
@dataclass(frozen=True, slots=True)
class ListCandidatesInput:
    # Cursor is "start" for the first page or the previous nextCursor; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Limit caps the page at 100 candidates; zero uses Ashby's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListCandidatesInput, '__module__', 'dex_connectors.ashby.models')


# CandidatePage exposes candidate identities and the cursor for the next page.
@dataclass(frozen=True, slots=True)
class CandidatePage:
    # Candidates omits contact details and other sensitive profile fields.
    candidates: tuple[CandidateProfile, ...] = ()
    # NextCursor is the cursor to pass to a later call when moreDataAvailable is true.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor', 'dex_json_omit_default': True})
    # MoreDataAvailable reports whether another page exists.
    more_data_available: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'moreDataAvailable'})
    # SyncToken is supplied by Ashby on the last page for later incremental synchronization.
    sync_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'syncToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'candidates', _replace_nil_slices(self.candidates, 1))


CandidatePage.__annotations__['candidates'] = tuple[CandidateProfile, ...] | None
CandidatePage.__dataclass_fields__['candidates'].type = tuple[CandidateProfile, ...] | None
setattr(CandidatePage, '__module__', 'dex_connectors.ashby.models')


# UpdateCandidateInput replaces the candidate's display name.
@dataclass(frozen=True, slots=True)
class UpdateCandidateInput:
    # CandidateID is the non-secret UUID of the candidate to rename.
    candidate_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'candidateId'})
    # Name is the complete new display name.
    name: str = ''


setattr(UpdateCandidateInput, '__module__', 'dex_connectors.ashby.models')


# GetCandidateInput selects a candidate by its non-secret Ashby ID.
@dataclass(frozen=True, slots=True)
class GetCandidateInput:
    # CandidateID is the ID shown in Ashby Candidates or returned by the API.
    candidate_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'candidateId'})


setattr(GetCandidateInput, '__module__', 'dex_connectors.ashby.models')
