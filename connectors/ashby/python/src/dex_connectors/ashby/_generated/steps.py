# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import ApplicationFeedbackPage, ApplicationPage, ApplicationSummary, CandidateNotePage, CandidatePage, CandidateProfile, CandidateProjectPage, CandidateSearchResults, GetApplicationInput, GetCandidateInput, GetInterviewInput, GetInterviewScheduleInput, GetJobInput, InterviewPage, InterviewSchedulePage, InterviewScheduleSummary, InterviewSummary, JobPage, JobSearchResults, JobSummary, ListApplicationFeedbackInput, ListApplicationsInput, ListCandidateNotesInput, ListCandidateProjectsInput, ListCandidatesInput, ListInterviewSchedulesInput, ListInterviewsInput, ListJobsInput, SearchCandidatesInput, SearchJobsInput

StepInput = TypeVar("StepInput")

def new_list_application_feedback_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListApplicationFeedbackInput],
    listed: dex.StepTarget[QueryResult[ApplicationFeedbackPage]],
    provider_rejected: dex.StepTarget[QueryResult[ApplicationFeedbackPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ApplicationFeedbackPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ApplicationFeedbackPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ApplicationFeedbackPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListApplicationFeedbackInput, ApplicationFeedbackPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_application_feedback"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_application_feedback_step, '__module__', 'dex_connectors.ashby.steps')

def new_list_interviews_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListInterviewsInput],
    listed: dex.StepTarget[QueryResult[InterviewPage]],
    provider_rejected: dex.StepTarget[QueryResult[InterviewPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InterviewPage]] | None = None,
    defect: dex.StepTarget[QueryResult[InterviewPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InterviewPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListInterviewsInput, InterviewPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_interviews"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_interviews_step, '__module__', 'dex_connectors.ashby.steps')

def new_get_interview_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInterviewInput],
    found: dex.StepTarget[QueryResult[InterviewSummary]],
    provider_rejected: dex.StepTarget[QueryResult[InterviewSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InterviewSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[InterviewSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InterviewSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInterviewInput, InterviewSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_interview"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_interview_step, '__module__', 'dex_connectors.ashby.steps')

def new_list_interview_schedules_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListInterviewSchedulesInput],
    listed: dex.StepTarget[QueryResult[InterviewSchedulePage]],
    provider_rejected: dex.StepTarget[QueryResult[InterviewSchedulePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InterviewSchedulePage]] | None = None,
    defect: dex.StepTarget[QueryResult[InterviewSchedulePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InterviewSchedulePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListInterviewSchedulesInput, InterviewSchedulePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_interview_schedules"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_interview_schedules_step, '__module__', 'dex_connectors.ashby.steps')

def new_get_interview_schedule_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInterviewScheduleInput],
    found: dex.StepTarget[QueryResult[InterviewScheduleSummary]],
    provider_rejected: dex.StepTarget[QueryResult[InterviewScheduleSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InterviewScheduleSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[InterviewScheduleSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InterviewScheduleSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInterviewScheduleInput, InterviewScheduleSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_interview_schedule"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_interview_schedule_step, '__module__', 'dex_connectors.ashby.steps')

def new_list_applications_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListApplicationsInput],
    listed: dex.StepTarget[QueryResult[ApplicationPage]],
    provider_rejected: dex.StepTarget[QueryResult[ApplicationPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ApplicationPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ApplicationPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ApplicationPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListApplicationsInput, ApplicationPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_applications"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_applications_step, '__module__', 'dex_connectors.ashby.steps')

def new_get_application_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetApplicationInput],
    found: dex.StepTarget[QueryResult[ApplicationSummary]],
    provider_rejected: dex.StepTarget[QueryResult[ApplicationSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ApplicationSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[ApplicationSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ApplicationSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetApplicationInput, ApplicationSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_application"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_application_step, '__module__', 'dex_connectors.ashby.steps')

def new_list_jobs_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListJobsInput],
    listed: dex.StepTarget[QueryResult[JobPage]],
    provider_rejected: dex.StepTarget[QueryResult[JobPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[JobPage]] | None = None,
    defect: dex.StepTarget[QueryResult[JobPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[JobPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListJobsInput, JobPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_jobs"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_jobs_step, '__module__', 'dex_connectors.ashby.steps')

def new_get_job_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetJobInput],
    found: dex.StepTarget[QueryResult[JobSummary]],
    provider_rejected: dex.StepTarget[QueryResult[JobSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[JobSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[JobSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[JobSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetJobInput, JobSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_job"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_job_step, '__module__', 'dex_connectors.ashby.steps')

def new_search_jobs_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchJobsInput],
    found: dex.StepTarget[QueryResult[JobSearchResults]],
    provider_rejected: dex.StepTarget[QueryResult[JobSearchResults]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[JobSearchResults]] | None = None,
    defect: dex.StepTarget[QueryResult[JobSearchResults]] | None = None,
    result_attribute: dex.Attribute[QueryResult[JobSearchResults]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchJobsInput, JobSearchResults]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "search_jobs"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_jobs_step, '__module__', 'dex_connectors.ashby.steps')

def new_list_candidate_notes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCandidateNotesInput],
    listed: dex.StepTarget[QueryResult[CandidateNotePage]],
    provider_rejected: dex.StepTarget[QueryResult[CandidateNotePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CandidateNotePage]] | None = None,
    defect: dex.StepTarget[QueryResult[CandidateNotePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CandidateNotePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCandidateNotesInput, CandidateNotePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_candidate_notes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_candidate_notes_step, '__module__', 'dex_connectors.ashby.steps')

def new_list_candidate_projects_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCandidateProjectsInput],
    listed: dex.StepTarget[QueryResult[CandidateProjectPage]],
    provider_rejected: dex.StepTarget[QueryResult[CandidateProjectPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CandidateProjectPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CandidateProjectPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CandidateProjectPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCandidateProjectsInput, CandidateProjectPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_candidate_projects"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_candidate_projects_step, '__module__', 'dex_connectors.ashby.steps')

def new_search_candidates_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchCandidatesInput],
    found: dex.StepTarget[QueryResult[CandidateSearchResults]],
    provider_rejected: dex.StepTarget[QueryResult[CandidateSearchResults]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CandidateSearchResults]] | None = None,
    defect: dex.StepTarget[QueryResult[CandidateSearchResults]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CandidateSearchResults]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchCandidatesInput, CandidateSearchResults]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "search_candidates"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_candidates_step, '__module__', 'dex_connectors.ashby.steps')

def new_list_candidates_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCandidatesInput],
    listed: dex.StepTarget[QueryResult[CandidatePage]],
    provider_rejected: dex.StepTarget[QueryResult[CandidatePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CandidatePage]] | None = None,
    defect: dex.StepTarget[QueryResult[CandidatePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CandidatePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCandidatesInput, CandidatePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_candidates"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_candidates_step, '__module__', 'dex_connectors.ashby.steps')

def new_get_candidate_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCandidateInput],
    found: dex.StepTarget[QueryResult[CandidateProfile]],
    not_found: dex.StepTarget[QueryResult[CandidateProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CandidateProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CandidateProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[CandidateProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CandidateProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCandidateInput, CandidateProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Ashby Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Ashby Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Ashby Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_candidate"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_candidate_step, '__module__', 'dex_connectors.ashby.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
