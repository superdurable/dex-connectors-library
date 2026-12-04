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

CONNECTOR_ID = "openai"
PROVIDER = "openai"
CREATE_RESPONSE_OPERATION_ID = "createResponse"
RETRIEVE_RESPONSE_OPERATION_ID = "retrieveResponse"
DELETE_RESPONSE_OPERATION_ID = "deleteResponse"
CREATE_CONVERSATION_OPERATION_ID = "createConversation"
RETRIEVE_CONVERSATION_OPERATION_ID = "retrieveConversation"
UPDATE_CONVERSATION_OPERATION_ID = "updateConversation"
DELETE_CONVERSATION_OPERATION_ID = "deleteConversation"
LIST_FILES_OPERATION_ID = "listFiles"
DELETE_FILE_OPERATION_ID = "deleteFile"
COMPLETED = "completed"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FAILED = "failed"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

CREATE_RESPONSE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_RESPONSE_OPERATION_ID),
    (
        BranchDefinition(COMPLETED, "OpenAI completed the response.", False),
        BranchDefinition(FAILED, "OpenAI returned a terminal failed or incomplete response. A cancelled response is not failed: the next attempt creates a new one.", True),
        BranchDefinition(PROVIDER_REJECTED, "OpenAI conclusively rejected the response request.", True),
        BranchDefinition(UNCERTAIN, "A request may have created a response that cannot be confirmed: the send cap was reached without a response ID observed or checkpointed, for example after HTTP 408 or 409, a 5xx other than 503, or a refusal status whose error body is incomplete; an error answer that names a response is checkpointed and read back by that ID, never resent, and selects uncertain when the read-back cannot confirm it; a lasting credential failure followed a possible create; a 2xx answer, streamed or not, yielded no readable response ID, so it is never resent; a resend was refused after an earlier possible create; or the stored response cannot be read back. The Responses API documents no deduplication of create requests.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=150),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=2), 2, timedelta(seconds=30), 8, timedelta(seconds=900)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

RETRIEVE_RESPONSE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, RETRIEVE_RESPONSE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The response exists and was returned.", False),
        BranchDefinition(NOT_FOUND, "The requested response does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "OpenAI conclusively rejected the response query.", True),
        BranchDefinition(INVALID_RESPONSE, "OpenAI returned an invalid or oversized response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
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
        BranchDefinition(DELETED, "OpenAI deleted the stored response.", False),
        BranchDefinition(NOT_FOUND, "The response no longer exists.", True),
        BranchDefinition(PROVIDER_REJECTED, "OpenAI rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "OpenAI returned an invalid deletion receipt.", True),
        BranchDefinition(DEFECT, "The response ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_CONVERSATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONVERSATION_OPERATION_ID),
    (
        BranchDefinition(CREATED, "OpenAI created the conversation.", False),
        BranchDefinition(PROVIDER_REJECTED, "OpenAI rejected the conversation request.", True),
        BranchDefinition(UNCERTAIN, "A sent request may have created a conversation that cannot be found without its ID.", True),
        BranchDefinition(DEFECT, "Input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

RETRIEVE_CONVERSATION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, RETRIEVE_CONVERSATION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "OpenAI returned the conversation.", False),
        BranchDefinition(NOT_FOUND, "The conversation does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "OpenAI rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "OpenAI returned invalid conversation data.", True),
        BranchDefinition(DEFECT, "Input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_CONVERSATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONVERSATION_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "OpenAI updated the conversation.", False),
        BranchDefinition(NOT_FOUND, "The conversation does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "OpenAI rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "OpenAI returned invalid conversation data.", True),
        BranchDefinition(DEFECT, "Input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CONVERSATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONVERSATION_OPERATION_ID),
    (
        BranchDefinition(DELETED, "OpenAI deleted the conversation.", False),
        BranchDefinition(NOT_FOUND, "The conversation no longer exists.", True),
        BranchDefinition(PROVIDER_REJECTED, "OpenAI rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "OpenAI returned an invalid deletion receipt.", True),
        BranchDefinition(DEFECT, "Input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_FILES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FILES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "OpenAI returned a file page.", False),
        BranchDefinition(PROVIDER_REJECTED, "OpenAI rejected the file list.", True),
        BranchDefinition(INVALID_RESPONSE, "OpenAI returned an invalid file page.", True),
        BranchDefinition(DEFECT, "Page parameters or connection are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_FILE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_FILE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "OpenAI deleted the file.", False),
        BranchDefinition(NOT_FOUND, "The file no longer exists.", True),
        BranchDefinition(PROVIDER_REJECTED, "OpenAI rejected file deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "OpenAI returned an invalid deletion receipt.", True),
        BranchDefinition(DEFECT, "File ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
