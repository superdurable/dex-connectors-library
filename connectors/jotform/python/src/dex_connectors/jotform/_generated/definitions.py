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

CONNECTOR_ID = "jotform"
PROVIDER = "jotform"
LIST_FORMS_OPERATION_ID = "listForms"
GET_SUBMISSION_OPERATION_ID = "getSubmission"
GET_FORM_OPERATION_ID = "getForm"
LIST_FORM_SUBMISSIONS_OPERATION_ID = "listFormSubmissions"
CREATE_FORM_OPERATION_ID = "createForm"
UPDATE_FORM_TITLE_OPERATION_ID = "updateFormTitle"
DELETE_FORM_OPERATION_ID = "deleteForm"
CREATE_SUBMISSION_OPERATION_ID = "createSubmission"
UPDATE_SUBMISSION_OPERATION_ID = "updateSubmission"
DELETE_SUBMISSION_OPERATION_ID = "deleteSubmission"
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

LIST_FORMS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FORMS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Jotform returned the selected form page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Jotform conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Jotform returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SUBMISSION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SUBMISSION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Jotform returned the submission metadata.", False),
        BranchDefinition(NOT_FOUND, "The submission does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Jotform conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Jotform returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_FORM_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_FORM_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Jotform returned the form.", False),
        BranchDefinition(NOT_FOUND, "Jotform did not find the form.", True),
        BranchDefinition(PROVIDER_REJECTED, "Jotform rejected the form lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Jotform returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_FORM_SUBMISSIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FORM_SUBMISSIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Jotform returned the submission page.", False),
        BranchDefinition(NOT_FOUND, "Jotform did not find the form.", True),
        BranchDefinition(PROVIDER_REJECTED, "Jotform rejected the submission list.", True),
        BranchDefinition(INVALID_RESPONSE, "Jotform returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_FORM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_FORM_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Jotform created the form.", False),
        BranchDefinition(PROVIDER_REJECTED, "Jotform conclusively rejected the form.", True),
        BranchDefinition(UNCERTAIN, "A possibly created form could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_FORM_TITLE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_FORM_TITLE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Jotform accepted the title update.", False),
        BranchDefinition(NOT_FOUND, "The form does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Jotform rejected the title update.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_FORM_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_FORM_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Jotform deleted the form.", False),
        BranchDefinition(NOT_FOUND, "The form does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Jotform rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_SUBMISSION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SUBMISSION_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Jotform created the submission.", False),
        BranchDefinition(PROVIDER_REJECTED, "Jotform conclusively rejected the submission.", True),
        BranchDefinition(UNCERTAIN, "A possibly created submission could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_SUBMISSION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SUBMISSION_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Jotform accepted the answer update.", False),
        BranchDefinition(NOT_FOUND, "The submission does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Jotform rejected the answer update.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SUBMISSION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SUBMISSION_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Jotform deleted the submission.", False),
        BranchDefinition(NOT_FOUND, "The submission does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Jotform rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Retired; unconfirmed successful writes retry.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
