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

CONNECTOR_ID = "google-search-console"
PROVIDER = "google-search-console"
GET_SITE_OPERATION_ID = "getSite"
QUERY_SEARCH_ANALYTICS_OPERATION_ID = "querySearchAnalytics"
LIST_SITEMAPS_OPERATION_ID = "listSitemaps"
GET_SITEMAP_OPERATION_ID = "getSitemap"
INSPECT_URL_OPERATION_ID = "inspectURL"
LIST_SITES_OPERATION_ID = "listSites"
DEFECT = "defect"
FOUND = "found"
INSPECTED = "inspected"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
QUERIED = "queried"

GET_SITE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SITE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the property.", False),
        BranchDefinition(NOT_FOUND, "The property is not accessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed property JSON.", True),
        BranchDefinition(DEFECT, "Local property URL or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

QUERY_SEARCH_ANALYTICS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, QUERY_SEARCH_ANALYTICS_OPERATION_ID),
    (
        BranchDefinition(QUERIED, "Google returned search performance rows.", False),
        BranchDefinition(NOT_FOUND, "The property is not accessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google conclusively rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed analytics JSON.", True),
        BranchDefinition(DEFECT, "Local property, date, row input, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SITEMAPS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SITEMAPS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned the sitemaps.", False),
        BranchDefinition(NOT_FOUND, "The property is not accessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google conclusively rejected the list.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed sitemap JSON.", True),
        BranchDefinition(DEFECT, "Local property URL or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SITEMAP_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SITEMAP_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the sitemap.", False),
        BranchDefinition(NOT_FOUND, "The sitemap is not submitted.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed sitemap JSON.", True),
        BranchDefinition(DEFECT, "Local property or sitemap URL or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

INSPECT_URL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, INSPECT_URL_OPERATION_ID),
    (
        BranchDefinition(INSPECTED, "Google returned the indexed URL status.", False),
        BranchDefinition(NOT_FOUND, "The property or URL is not accessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google conclusively rejected the inspection.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed inspection JSON.", True),
        BranchDefinition(DEFECT, "Local property or page URL or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SITES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SITES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned the accessible properties.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
