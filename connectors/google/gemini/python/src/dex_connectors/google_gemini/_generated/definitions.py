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

CONNECTOR_ID = "gemini"
PROVIDER = "google"
GENERATE_CONTENT_OPERATION_ID = "generateContent"
LIST_FILE_SEARCH_STORES_OPERATION_ID = "listFileSearchStores"
GET_FILE_SEARCH_STORE_OPERATION_ID = "getFileSearchStore"
CREATE_FILE_SEARCH_STORE_OPERATION_ID = "createFileSearchStore"
DELETE_FILE_SEARCH_STORE_OPERATION_ID = "deleteFileSearchStore"
BLOCKED = "blocked"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
GENERATED = "generated"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
TRUNCATED = "truncated"
UNCERTAIN = "uncertain"

GENERATE_CONTENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GENERATE_CONTENT_OPERATION_ID),
    (
        BranchDefinition(GENERATED, "Gemini finished the first candidate normally and returned its text.", False),
        BranchDefinition(TRUNCATED, "Gemini stopped the first candidate at the output token limit and returned any partial text.", True),
        BranchDefinition(BLOCKED, "Gemini blocked the prompt or stopped the candidate for safety, recitation, or another content policy.", True),
        BranchDefinition(PROVIDER_REJECTED, "Gemini conclusively rejected the request, such as an invalid argument, a denied permission, or an unknown model.", True),
        BranchDefinition(INVALID_RESPONSE, "Gemini returned a malformed, oversized, or unusable response, such as no candidate or an unrecognized finish reason.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=300),
        1,
        heartbeat_timeout=timedelta(seconds=300),
        execute_retry=RetryPolicy(timedelta(seconds=2), 2, timedelta(seconds=60), 3, timedelta(seconds=600)),
    ),
)

LIST_FILE_SEARCH_STORES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FILE_SEARCH_STORES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Gemini returned the requested File Search stores page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Gemini conclusively rejected the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Gemini returned malformed or oversized store JSON.", True),
        BranchDefinition(DEFECT, "Local page input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_FILE_SEARCH_STORE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_FILE_SEARCH_STORE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Gemini returned the store.", False),
        BranchDefinition(NOT_FOUND, "No store has that name.", True),
        BranchDefinition(PROVIDER_REJECTED, "Gemini conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Gemini returned malformed or oversized store JSON.", True),
        BranchDefinition(DEFECT, "Local store name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_FILE_SEARCH_STORE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_FILE_SEARCH_STORE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Gemini created or read back the store.", False),
        BranchDefinition(PROVIDER_REJECTED, "Gemini conclusively rejected the create.", True),
        BranchDefinition(UNCERTAIN, "A prior create may have succeeded but read-back could not confirm it after the send cap.", True),
        BranchDefinition(DEFECT, "Local store input, credentials, or checkpoint are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DELETE_FILE_SEARCH_STORE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_FILE_SEARCH_STORE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Gemini deleted the store or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Gemini conclusively rejected the delete.", True),
        BranchDefinition(DEFECT, "Local store name or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
