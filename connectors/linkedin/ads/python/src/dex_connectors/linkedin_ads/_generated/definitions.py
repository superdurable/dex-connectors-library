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

CONNECTOR_ID = "linkedin-ads"
PROVIDER = "linkedin-ads"
LIST_AD_ACCOUNTS_OPERATION_ID = "listAdAccounts"
LIST_CAMPAIGN_GROUPS_OPERATION_ID = "listCampaignGroups"
LIST_CAMPAIGNS_OPERATION_ID = "listCampaigns"
LIST_CREATIVES_OPERATION_ID = "listCreatives"
GET_AD_ACCOUNT_OPERATION_ID = "getAdAccount"
GET_CAMPAIGN_GROUP_OPERATION_ID = "getCampaignGroup"
GET_CAMPAIGN_OPERATION_ID = "getCampaign"
GET_CREATIVE_OPERATION_ID = "getCreative"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

LIST_AD_ACCOUNTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_AD_ACCOUNTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "LinkedIn returned the selected ad account page.", False),
        BranchDefinition(PROVIDER_REJECTED, "LinkedIn conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "LinkedIn returned malformed or oversized account JSON.", True),
        BranchDefinition(DEFECT, "Page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CAMPAIGN_GROUPS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CAMPAIGN_GROUPS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "LinkedIn returned the matching campaign groups.", False),
        BranchDefinition(PROVIDER_REJECTED, "LinkedIn conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "LinkedIn returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Search input or credentials are invalid.", True),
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
        BranchDefinition(LISTED, "LinkedIn returned the matching campaigns.", False),
        BranchDefinition(PROVIDER_REJECTED, "LinkedIn conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "LinkedIn returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Search input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CREATIVES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CREATIVES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "LinkedIn returned the matching creatives.", False),
        BranchDefinition(PROVIDER_REJECTED, "LinkedIn conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "LinkedIn returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Search input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_AD_ACCOUNT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_AD_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "LinkedIn returned the account.", False),
        BranchDefinition(NOT_FOUND, "LinkedIn did not expose the account.", True),
        BranchDefinition(PROVIDER_REJECTED, "LinkedIn rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "LinkedIn returned invalid account JSON.", True),
        BranchDefinition(DEFECT, "Account ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CAMPAIGN_GROUP_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CAMPAIGN_GROUP_OPERATION_ID),
    (
        BranchDefinition(FOUND, "LinkedIn returned the campaign group.", False),
        BranchDefinition(NOT_FOUND, "LinkedIn did not expose the group.", True),
        BranchDefinition(PROVIDER_REJECTED, "LinkedIn rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "LinkedIn returned invalid group JSON.", True),
        BranchDefinition(DEFECT, "Account or group ID is invalid.", True),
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
        BranchDefinition(FOUND, "LinkedIn returned the campaign.", False),
        BranchDefinition(NOT_FOUND, "LinkedIn did not expose the campaign.", True),
        BranchDefinition(PROVIDER_REJECTED, "LinkedIn rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "LinkedIn returned invalid campaign JSON.", True),
        BranchDefinition(DEFECT, "Account or campaign ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CREATIVE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CREATIVE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "LinkedIn returned the creative.", False),
        BranchDefinition(NOT_FOUND, "LinkedIn did not expose the creative.", True),
        BranchDefinition(PROVIDER_REJECTED, "LinkedIn rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "LinkedIn returned invalid creative JSON.", True),
        BranchDefinition(DEFECT, "Account ID or creative URN is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
