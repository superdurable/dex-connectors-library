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

CONNECTOR_ID = "google-firestore"
PROVIDER = "google-firestore"
LIST_DOCUMENT_DETAILS_OPERATION_ID = "listDocumentDetails"
GET_DOCUMENT_OPERATION_ID = "getDocument"
CREATE_DOCUMENT_OPERATION_ID = "createDocument"
PUT_DOCUMENT_OPERATION_ID = "putDocument"
DELETE_DOCUMENT_OPERATION_ID = "deleteDocument"
RUN_DOCUMENT_QUERY_OPERATION_ID = "runDocumentQuery"
LIST_ROOT_COLLECTIONS_OPERATION_ID = "listRootCollections"
LIST_DOCUMENTS_OPERATION_ID = "listDocuments"
ALREADY_EXISTS = "alreadyExists"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
QUERIED = "queried"
UNCERTAIN = "uncertain"
WRITTEN = "written"

LIST_DOCUMENT_DETAILS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DOCUMENT_DETAILS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Firestore returned a document content page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Firestore rejected the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Firestore returned invalid JSON.", True),
        BranchDefinition(DEFECT, "The page input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_DOCUMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Firestore returned the document.", False),
        BranchDefinition(NOT_FOUND, "The document does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Firestore rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Firestore returned invalid JSON.", True),
        BranchDefinition(DEFECT, "The document identity or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_DOCUMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Firestore created the document.", False),
        BranchDefinition(ALREADY_EXISTS, "Kept for compatibility; an unconfirmed conflict repeats or becomes uncertain.", True),
        BranchDefinition(PROVIDER_REJECTED, "Firestore rejected the create.", True),
        BranchDefinition(UNCERTAIN, "A prior create could not be confirmed after the send cap.", True),
        BranchDefinition(DEFECT, "The document input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

PUT_DOCUMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PUT_DOCUMENT_OPERATION_ID),
    (
        BranchDefinition(WRITTEN, "Firestore replaced or created the document.", False),
        BranchDefinition(PROVIDER_REJECTED, "Firestore rejected the write.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility; damaged write responses now retry.", True),
        BranchDefinition(DEFECT, "The document input or connection is invalid.", True),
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
        BranchDefinition(DELETED, "The document is absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Firestore rejected the deletion.", True),
        BranchDefinition(DEFECT, "The document identity or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

RUN_DOCUMENT_QUERY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, RUN_DOCUMENT_QUERY_OPERATION_ID),
    (
        BranchDefinition(QUERIED, "Firestore returned query results.", False),
        BranchDefinition(PROVIDER_REJECTED, "Firestore rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Firestore returned invalid JSON.", True),
        BranchDefinition(DEFECT, "The query input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ROOT_COLLECTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ROOT_COLLECTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Firestore returned collection IDs.", False),
        BranchDefinition(PROVIDER_REJECTED, "Firestore rejected the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Firestore returned invalid JSON.", True),
        BranchDefinition(DEFECT, "The project input or connection is invalid.", True),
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
        BranchDefinition(LISTED, "Firestore returned the selected document page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Firestore conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Firestore returned malformed or oversized document JSON.", True),
        BranchDefinition(DEFECT, "Local project, collection, or page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
