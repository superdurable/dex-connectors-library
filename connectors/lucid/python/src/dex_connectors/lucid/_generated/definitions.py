# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "lucid"
PROVIDER = "lucid"
LIST_DOCUMENTS_OPERATION_ID = "listDocuments"
GET_DOCUMENT_OPERATION_ID = "getDocument"
SEARCH_DOCUMENTS_OPERATION_ID = "searchDocuments"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

LIST_DOCUMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DOCUMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Lucid returned one document page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lucid conclusively rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Lucid returned malformed or oversized search data.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Lucid returned the selected document.", False),
        BranchDefinition(NOT_FOUND, "Lucid reported the document missing.", True),
        BranchDefinition(PROVIDER_REJECTED, "Lucid conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Lucid returned malformed or oversized document JSON.", True),
        BranchDefinition(DEFECT, "Document ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_DOCUMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_DOCUMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Lucid returned one matching document page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Lucid conclusively rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Lucid returned malformed or oversized search data.", True),
        BranchDefinition(DEFECT, "Keywords, cursor, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
