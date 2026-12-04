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

CONNECTOR_ID = "dropbox-sign"
PROVIDER = "dropbox-sign"
GET_SIGNATURE_REQUEST_OPERATION_ID = "getSignatureRequest"
LIST_SIGNATURE_REQUESTS_OPERATION_ID = "listSignatureRequests"
SEND_SIGNATURE_REQUEST_OPERATION_ID = "sendSignatureRequest"
SEND_SIGNATURE_REQUEST_WITH_TEMPLATE_OPERATION_ID = "sendSignatureRequestWithTemplate"
CANCEL_INCOMPLETE_SIGNATURE_REQUEST_OPERATION_ID = "cancelIncompleteSignatureRequest"
REMIND_SIGNATURE_REQUEST_OPERATION_ID = "remindSignatureRequest"
UPDATE_SIGNER_NAME_OPERATION_ID = "updateSignerName"
LIST_TEMPLATES_OPERATION_ID = "listTemplates"
GET_TEMPLATE_OPERATION_ID = "getTemplate"
DELETE_TEMPLATE_OPERATION_ID = "deleteTemplate"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
QUEUED = "queued"
REMINDED = "reminded"
SENT = "sent"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_SIGNATURE_REQUEST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SIGNATURE_REQUEST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Dropbox Sign returned the signature request.", False),
        BranchDefinition(NOT_FOUND, "Dropbox Sign did not expose the request.", True),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox Sign conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox Sign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SIGNATURE_REQUESTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SIGNATURE_REQUESTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Dropbox Sign returned a signature request page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox Sign conclusively rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox Sign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEND_SIGNATURE_REQUEST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_SIGNATURE_REQUEST_OPERATION_ID),
    (
        BranchDefinition(SENT, "Dropbox Sign returned the sent request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox Sign conclusively rejected the send.", True),
        BranchDefinition(DEFECT, "Document URL and signer input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The bounded send count ended without a confirmed request.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_SIGNATURE_REQUEST_WITH_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_SIGNATURE_REQUEST_WITH_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(SENT, "Dropbox Sign returned the templated request.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox Sign conclusively rejected the templated send.", True),
        BranchDefinition(DEFECT, "Template or signer input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The bounded send count ended without a confirmed request.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CANCEL_INCOMPLETE_SIGNATURE_REQUEST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_INCOMPLETE_SIGNATURE_REQUEST_OPERATION_ID),
    (
        BranchDefinition(QUEUED, "Dropbox Sign queued cancellation.", False),
        BranchDefinition(NOT_FOUND, "The request is unavailable.", True),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox Sign rejected cancellation.", True),
        BranchDefinition(DEFECT, "Request ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMIND_SIGNATURE_REQUEST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMIND_SIGNATURE_REQUEST_OPERATION_ID),
    (
        BranchDefinition(REMINDED, "Dropbox Sign returned the request after sending the reminder.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox Sign conclusively rejected the reminder.", True),
        BranchDefinition(DEFECT, "Request ID and signer email or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The bounded send count ended without reminder confirmation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_SIGNER_NAME_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SIGNER_NAME_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Dropbox Sign accepted the signer name update.", False),
        BranchDefinition(NOT_FOUND, "Dropbox Sign did not expose the signature request.", True),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox Sign conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox Sign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_TEMPLATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TEMPLATES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Dropbox Sign returned a template page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox Sign rejected template listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox Sign returned invalid template data.", True),
        BranchDefinition(DEFECT, "Template page options or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TEMPLATE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Dropbox Sign returned the selected template.", False),
        BranchDefinition(NOT_FOUND, "The template is unavailable.", True),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox Sign rejected template retrieval.", True),
        BranchDefinition(INVALID_RESPONSE, "Dropbox Sign returned invalid template data.", True),
        BranchDefinition(DEFECT, "Template ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_TEMPLATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The template is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Dropbox Sign rejected template deletion.", True),
        BranchDefinition(DEFECT, "Template ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
