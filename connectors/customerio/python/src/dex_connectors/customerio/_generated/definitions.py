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

CONNECTOR_ID = "customerio"
PROVIDER = "customerio"
GET_CUSTOMERS_BY_EMAIL_OPERATION_ID = "getCustomersByEmail"
GET_CAMPAIGN_OPERATION_ID = "getCampaign"
LIST_CAMPAIGNS_OPERATION_ID = "listCampaigns"
GET_CAMPAIGN_METRICS_OPERATION_ID = "getCampaignMetrics"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

GET_CUSTOMERS_BY_EMAIL_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CUSTOMERS_BY_EMAIL_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Customer.io returned matching customer IDs, possibly empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "Customer.io conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Customer.io returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CAMPAIGN_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Customer.io returned the campaign.", False),
        BranchDefinition(NOT_FOUND, "No accessible campaign has this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Customer.io rejected the campaign lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Customer.io returned invalid or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or App API credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Customer.io returned the campaign list.", False),
        BranchDefinition(PROVIDER_REJECTED, "Customer.io rejected the campaign list.", True),
        BranchDefinition(INVALID_RESPONSE, "Customer.io returned invalid or oversized JSON.", True),
        BranchDefinition(DEFECT, "App API credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CAMPAIGN_METRICS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CAMPAIGN_METRICS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Customer.io returned campaign metric series.", False),
        BranchDefinition(NOT_FOUND, "No accessible campaign has this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Customer.io rejected the metrics request.", True),
        BranchDefinition(INVALID_RESPONSE, "Customer.io returned invalid or oversized JSON.", True),
        BranchDefinition(DEFECT, "Input or App API credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
