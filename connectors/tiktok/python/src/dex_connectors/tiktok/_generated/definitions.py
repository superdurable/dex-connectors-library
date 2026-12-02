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

CONNECTOR_ID = "tiktok-business"
PROVIDER = "tiktok-business"
LIST_CAMPAIGNS_OPERATION_ID = "listCampaigns"
CREATE_AD_OPERATION_ID = "createAd"
UPDATE_AD_OPERATION_ID = "updateAd"
CREATE_ADGROUP_OPERATION_ID = "createAdgroup"
UPDATE_ADGROUP_OPERATION_ID = "updateAdgroup"
CREATE_CAMPAIGN_OPERATION_ID = "createCampaign"
UPDATE_CAMPAIGN_OPERATION_ID = "updateCampaign"
UPDATE_CAMPAIGN_STATUS_OPERATION_ID = "updateCampaignStatus"
UPDATE_ADGROUP_STATUS_OPERATION_ID = "updateAdgroupStatus"
UPDATE_AD_STATUS_OPERATION_ID = "updateAdStatus"
LIST_ADGROUPS_OPERATION_ID = "listAdgroups"
LIST_ADS_OPERATION_ID = "listAds"
CREATED = "created"
DEFECT = "defect"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_CAMPAIGNS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CAMPAIGNS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "TikTok returned a campaign page, possibly empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the query or token.", True),
        BranchDefinition(INVALID_RESPONSE, "TikTok returned malformed or oversized campaign JSON.", True),
        BranchDefinition(DEFECT, "Advertiser ID, pagination, or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_AD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_AD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "TikTok created the ad and returned its ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the create.", True),
        BranchDefinition(UNCERTAIN, "TikTok may have created the ad but no ID was confirmed after the send cap.", True),
        BranchDefinition(DEFECT, "Local input, credentials, or checkpoint are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_AD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_AD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "TikTok confirmed the ad update.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "TikTok returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_ADGROUP_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ADGROUP_OPERATION_ID),
    (
        BranchDefinition(CREATED, "TikTok created the ad group and returned its ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the create.", True),
        BranchDefinition(UNCERTAIN, "TikTok may have created the ad group but no ID was confirmed after the send cap.", True),
        BranchDefinition(DEFECT, "Local input, credentials, or checkpoint are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_ADGROUP_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ADGROUP_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "TikTok confirmed the ad group update.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "TikTok returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(CREATED, "TikTok created the campaign and returned its ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the create.", True),
        BranchDefinition(UNCERTAIN, "TikTok may have created the campaign but no ID was confirmed after the send cap.", True),
        BranchDefinition(DEFECT, "Local input, credentials, or checkpoint are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "TikTok confirmed the campaign update.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "TikTok returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_CAMPAIGN_STATUS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CAMPAIGN_STATUS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "TikTok confirmed the campaign status.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the status change.", True),
        BranchDefinition(INVALID_RESPONSE, "TikTok returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Advertiser ID, campaign ID, status, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_ADGROUP_STATUS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ADGROUP_STATUS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "TikTok confirmed the adgroup status.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the status change.", True),
        BranchDefinition(INVALID_RESPONSE, "TikTok returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Advertiser ID, adgroup ID, status, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_AD_STATUS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_AD_STATUS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "TikTok confirmed the ad status.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the status change.", True),
        BranchDefinition(INVALID_RESPONSE, "TikTok returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Advertiser ID, ad ID, status, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_ADGROUPS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ADGROUPS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "TikTok returned an ad group page.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the query or token.", True),
        BranchDefinition(INVALID_RESPONSE, "TikTok returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Advertiser ID or pagination is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ADS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ADS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "TikTok returned an ad page.", False),
        BranchDefinition(PROVIDER_REJECTED, "TikTok conclusively rejected the query or token.", True),
        BranchDefinition(INVALID_RESPONSE, "TikTok returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Advertiser ID or pagination is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
