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

CONNECTOR_ID = "pandadoc"
PROVIDER = "pandadoc"
GET_DOCUMENT_OPERATION_ID = "getDocument"
LIST_DOCUMENTS_OPERATION_ID = "listDocuments"
UPDATE_DOCUMENT_OPERATION_ID = "updateDocument"
DELETE_DOCUMENT_OPERATION_ID = "deleteDocument"
CREATE_DOCUMENT_OPERATION_ID = "createDocument"
SEND_DOCUMENT_OPERATION_ID = "sendDocument"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SENT = "sent"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_DOCUMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "PandaDoc returned the document.", False),
        BranchDefinition(NOT_FOUND, "PandaDoc did not expose the document.", True),
        BranchDefinition(PROVIDER_REJECTED, "PandaDoc conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "PandaDoc returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_DOCUMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DOCUMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "PandaDoc returned a document page.", False),
        BranchDefinition(PROVIDER_REJECTED, "PandaDoc rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "PandaDoc returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The page request or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_DOCUMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "PandaDoc accepted the draft update.", False),
        BranchDefinition(NOT_FOUND, "The document does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "PandaDoc rejected the draft update.", True),
        BranchDefinition(DEFECT, "The document ID, name, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_DOCUMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "PandaDoc deleted the document or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "PandaDoc rejected the deletion.", True),
        BranchDefinition(DEFECT, "The document ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_DOCUMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "PandaDoc returned the new document.", False),
        BranchDefinition(PROVIDER_REJECTED, "PandaDoc rejected creation.", True),
        BranchDefinition(UNCERTAIN, "Creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "The template, recipients, name, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_DOCUMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(SENT, "PandaDoc accepted the send request.", False),
        BranchDefinition(NOT_FOUND, "The document does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "PandaDoc rejected the send request.", True),
        BranchDefinition(UNCERTAIN, "The document may have been sent but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "The document ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
