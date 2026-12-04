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

CONNECTOR_ID = "meta-ads-insights"
PROVIDER = "meta-ads-insights"
LIST_ADS_OPERATION_ID = "listAds"
LIST_AD_SETS_OPERATION_ID = "listAdSets"
LIST_CAMPAIGNS_OPERATION_ID = "listCampaigns"
GET_INSIGHTS_OPERATION_ID = "getInsights"
GET_AD_OPERATION_ID = "getAd"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

LIST_ADS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ADS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Meta returned one ads page.", False),
        BranchDefinition(NOT_FOUND, "The ad account is missing or inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Meta definitively rejected the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Meta returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_AD_SETS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_AD_SETS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Meta returned one ad sets page.", False),
        BranchDefinition(NOT_FOUND, "The ad account is missing or inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Meta definitively rejected the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Meta returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CAMPAIGNS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CAMPAIGNS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Meta returned one campaigns page.", False),
        BranchDefinition(NOT_FOUND, "The ad account is missing or inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Meta definitively rejected the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Meta returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INSIGHTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INSIGHTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Meta returned one insights page.", False),
        BranchDefinition(NOT_FOUND, "The ad object is missing or inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Meta definitively rejected the insights lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Meta returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_AD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_AD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Meta returned the ad.", False),
        BranchDefinition(NOT_FOUND, "The ad is missing or inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Meta definitively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Meta returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
