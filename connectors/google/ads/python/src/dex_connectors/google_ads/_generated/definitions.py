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

CONNECTOR_ID = "google-ads"
PROVIDER = "google-ads"
LIST_ACCESSIBLE_CUSTOMERS_OPERATION_ID = "listAccessibleCustomers"
LIST_CAMPAIGNS_OPERATION_ID = "listCampaigns"
GET_CAMPAIGN_OPERATION_ID = "getCampaign"
CREATE_CAMPAIGN_OPERATION_ID = "createCampaign"
UPDATE_CAMPAIGN_STATUS_OPERATION_ID = "updateCampaignStatus"
REMOVE_CAMPAIGN_OPERATION_ID = "removeCampaign"
CREATED = "created"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REMOVED = "removed"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_ACCESSIBLE_CUSTOMERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACCESSIBLE_CUSTOMERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google Ads returned the directly accessible customer names.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google Ads conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Google Ads returned malformed or oversized customer JSON.", True),
        BranchDefinition(DEFECT, "Local result limit or connection credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Google Ads returned a campaign page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google Ads rejected the campaign search.", True),
        BranchDefinition(INVALID_RESPONSE, "Google Ads returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The customer or manager ID is invalid.", True),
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
        BranchDefinition(FOUND, "Google Ads returned the campaign.", False),
        BranchDefinition(NOT_FOUND, "No matching campaign is visible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Google Ads rejected the campaign search.", True),
        BranchDefinition(INVALID_RESPONSE, "Google Ads returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The customer, manager, or campaign ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Google Ads created the paused campaign.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google Ads rejected the create.", True),
        BranchDefinition(DEFECT, "Required campaign fields or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "A prior create may have succeeded.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CAMPAIGN_STATUS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CAMPAIGN_STATUS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Google Ads set the campaign status.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google Ads rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility; damaged update responses now retry.", True),
        BranchDefinition(DEFECT, "Campaign identity, status, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMOVE_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "Google Ads removed the campaign.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google Ads rejected the removal.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility; damaged removal responses now retry.", True),
        BranchDefinition(DEFECT, "Campaign identity or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
