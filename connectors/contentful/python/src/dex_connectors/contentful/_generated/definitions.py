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

CONNECTOR_ID = "contentful"
PROVIDER = "contentful"
GET_ENTRY_OPERATION_ID = "getEntry"
LIST_ENTRIES_OPERATION_ID = "listEntries"
GET_ASSET_OPERATION_ID = "getAsset"
LIST_ASSETS_OPERATION_ID = "listAssets"
GET_CONTENT_TYPE_OPERATION_ID = "getContentType"
LIST_CONTENT_TYPES_OPERATION_ID = "listContentTypes"
GET_SPACE_OPERATION_ID = "getSpace"
LIST_LOCALES_OPERATION_ID = "listLocales"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

GET_ENTRY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ENTRY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Get one published Contentful entry.", False),
        BranchDefinition(NOT_FOUND, "The requested provider resource does not exist or is not visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ENTRIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ENTRIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List one page of published entries in a space and environment.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ASSET_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ASSET_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Contentful returned one published asset.", False),
        BranchDefinition(NOT_FOUND, "The resource does not exist or is not published.", True),
        BranchDefinition(PROVIDER_REJECTED, "Contentful rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Contentful returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ASSETS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ASSETS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Contentful returned a page of published assets.", False),
        BranchDefinition(PROVIDER_REJECTED, "Contentful rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Contentful returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTENT_TYPE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTENT_TYPE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Contentful returned one published content type.", False),
        BranchDefinition(NOT_FOUND, "The resource does not exist or is not published.", True),
        BranchDefinition(PROVIDER_REJECTED, "Contentful rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Contentful returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTENT_TYPES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTENT_TYPES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Contentful returned a page of published content types.", False),
        BranchDefinition(PROVIDER_REJECTED, "Contentful rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Contentful returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SPACE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SPACE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Contentful returned one space and its locales.", False),
        BranchDefinition(NOT_FOUND, "The resource does not exist or is not published.", True),
        BranchDefinition(PROVIDER_REJECTED, "Contentful rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Contentful returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_LOCALES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LOCALES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Contentful returned the locales of one environment.", False),
        BranchDefinition(PROVIDER_REJECTED, "Contentful rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Contentful returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input, configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
