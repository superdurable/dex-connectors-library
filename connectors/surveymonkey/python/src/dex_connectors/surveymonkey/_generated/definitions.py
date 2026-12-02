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

CONNECTOR_ID = "surveymonkey"
PROVIDER = "surveymonkey"
LIST_SURVEYS_OPERATION_ID = "listSurveys"
GET_RESPONSE_OPERATION_ID = "getResponse"
GET_SURVEY_OPERATION_ID = "getSurvey"
CREATE_SURVEY_OPERATION_ID = "createSurvey"
UPDATE_SURVEY_OPERATION_ID = "updateSurvey"
DELETE_SURVEY_OPERATION_ID = "deleteSurvey"
LIST_COLLECTORS_OPERATION_ID = "listCollectors"
GET_COLLECTOR_OPERATION_ID = "getCollector"
CREATE_COLLECTOR_OPERATION_ID = "createCollector"
UPDATE_COLLECTOR_OPERATION_ID = "updateCollector"
DELETE_COLLECTOR_OPERATION_ID = "deleteCollector"
LIST_RESPONSES_OPERATION_ID = "listResponses"
DELETE_RESPONSE_OPERATION_ID = "deleteResponse"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_SURVEYS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SURVEYS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "SurveyMonkey returned the selected survey page.", False),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "SurveyMonkey returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_RESPONSE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_RESPONSE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "SurveyMonkey returned response metadata.", False),
        BranchDefinition(NOT_FOUND, "The survey response does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "SurveyMonkey returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SURVEY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SURVEY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "SurveyMonkey returned the survey.", False),
        BranchDefinition(NOT_FOUND, "The survey does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "SurveyMonkey returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_SURVEY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SURVEY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "SurveyMonkey created the survey.", False),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The survey may exist, but the create response could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_SURVEY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SURVEY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "SurveyMonkey updated the survey.", False),
        BranchDefinition(NOT_FOUND, "The survey does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "SurveyMonkey returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SURVEY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SURVEY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "SurveyMonkey deleted the survey or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_COLLECTORS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_COLLECTORS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "SurveyMonkey returned a collector page.", False),
        BranchDefinition(NOT_FOUND, "The survey does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "SurveyMonkey returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_COLLECTOR_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_COLLECTOR_OPERATION_ID),
    (
        BranchDefinition(FOUND, "SurveyMonkey returned the collector.", False),
        BranchDefinition(NOT_FOUND, "The collector does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "SurveyMonkey returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_COLLECTOR_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_COLLECTOR_OPERATION_ID),
    (
        BranchDefinition(CREATED, "SurveyMonkey created the collector.", False),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The collector may exist, but the create response could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_COLLECTOR_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_COLLECTOR_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "SurveyMonkey updated the collector.", False),
        BranchDefinition(NOT_FOUND, "The collector does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "SurveyMonkey returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_COLLECTOR_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_COLLECTOR_OPERATION_ID),
    (
        BranchDefinition(DELETED, "SurveyMonkey deleted the collector or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_RESPONSES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_RESPONSES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "SurveyMonkey returned a response ID page.", False),
        BranchDefinition(NOT_FOUND, "The survey does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "SurveyMonkey returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_RESPONSE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_RESPONSE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "SurveyMonkey deleted the response or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "SurveyMonkey conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
