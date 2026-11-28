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

CONNECTOR_ID = "newsapi"
PROVIDER = "newsapi"
SEARCH_ARTICLES_OPERATION_ID = "searchArticles"
GET_TOP_HEADLINES_OPERATION_ID = "getTopHeadlines"
LIST_SOURCES_OPERATION_ID = "listSources"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
PROVIDER_REJECTED = "providerRejected"
SEARCHED = "searched"

SEARCH_ARTICLES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_ARTICLES_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "NewsAPI returned one page of matching articles, possibly empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "NewsAPI conclusively rejected the search, such as an invalid or exhausted API key, a request the plan does not permit, or an unknown source.", True),
        BranchDefinition(INVALID_RESPONSE, "NewsAPI returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TOP_HEADLINES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TOP_HEADLINES_OPERATION_ID),
    (
        BranchDefinition(FOUND, "NewsAPI returned a headline page.", False),
        BranchDefinition(PROVIDER_REJECTED, "NewsAPI rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "NewsAPI returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SOURCES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SOURCES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "NewsAPI returned available publishers.", False),
        BranchDefinition(PROVIDER_REJECTED, "NewsAPI rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "NewsAPI returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
