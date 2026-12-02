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

CONNECTOR_ID = "microsoft-advertising"
PROVIDER = "microsoft-advertising"
LIST_ADS_OPERATION_ID = "listAds"
GET_AD_OPERATION_ID = "getAd"
CREATE_RESPONSIVE_SEARCH_AD_OPERATION_ID = "createResponsiveSearchAd"
UPDATE_AD_OPERATION_ID = "updateAd"
DELETE_AD_OPERATION_ID = "deleteAd"
LIST_KEYWORDS_OPERATION_ID = "listKeywords"
GET_KEYWORD_OPERATION_ID = "getKeyword"
CREATE_KEYWORD_OPERATION_ID = "createKeyword"
UPDATE_KEYWORD_OPERATION_ID = "updateKeyword"
DELETE_KEYWORD_OPERATION_ID = "deleteKeyword"
LIST_AD_GROUPS_OPERATION_ID = "listAdGroups"
GET_AD_GROUP_OPERATION_ID = "getAdGroup"
CREATE_AD_GROUP_OPERATION_ID = "createAdGroup"
UPDATE_AD_GROUP_OPERATION_ID = "updateAdGroup"
DELETE_AD_GROUP_OPERATION_ID = "deleteAdGroup"
GET_CAMPAIGN_OPERATION_ID = "getCampaign"
CREATE_CAMPAIGN_OPERATION_ID = "createCampaign"
UPDATE_CAMPAIGN_OPERATION_ID = "updateCampaign"
DELETE_CAMPAIGN_OPERATION_ID = "deleteCampaign"
LIST_CAMPAIGNS_OPERATION_ID = "listCampaigns"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_ADS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ADS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Microsoft Advertising returned the ads.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The ad response was invalid.", True),
        BranchDefinition(DEFECT, "The account or ad group ID is invalid.", True),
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
        BranchDefinition(FOUND, "Microsoft Advertising returned the ad.", False),
        BranchDefinition(NOT_FOUND, "No ad has the requested ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The ad response was invalid.", True),
        BranchDefinition(DEFECT, "The account, ad group, or ad ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_RESPONSIVE_SEARCH_AD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_RESPONSIVE_SEARCH_AD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Microsoft Advertising created the ad.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the ad.", True),
        BranchDefinition(UNCERTAIN, "The ad create outcome cannot be confirmed.", True),
        BranchDefinition(DEFECT, "The account, ad group, URL, or copy is invalid.", True),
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
        BranchDefinition(UPDATED, "Microsoft Advertising updated the ad.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "The update response was invalid.", True),
        BranchDefinition(DEFECT, "The account, ad group, ad, or status is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_AD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_AD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Microsoft Advertising deleted the ad.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the delete.", True),
        BranchDefinition(INVALID_RESPONSE, "The delete response was invalid.", True),
        BranchDefinition(DEFECT, "The account, ad group, or ad ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_KEYWORDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_KEYWORDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Microsoft Advertising returned the keywords.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The keyword response was invalid.", True),
        BranchDefinition(DEFECT, "The account or ad group ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_KEYWORD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_KEYWORD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Microsoft Advertising returned the keyword.", False),
        BranchDefinition(NOT_FOUND, "No keyword has the requested ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The keyword response was invalid.", True),
        BranchDefinition(DEFECT, "The account, ad group, or keyword ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_KEYWORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_KEYWORD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Microsoft Advertising created the keyword.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the create.", True),
        BranchDefinition(UNCERTAIN, "The keyword create outcome cannot be confirmed.", True),
        BranchDefinition(DEFECT, "The account, ad group, text, or match type is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_KEYWORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_KEYWORD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Microsoft Advertising updated the keyword.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "The update response was invalid.", True),
        BranchDefinition(DEFECT, "The account, ad group, keyword, or status is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_KEYWORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_KEYWORD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Microsoft Advertising deleted the keyword.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the delete.", True),
        BranchDefinition(INVALID_RESPONSE, "The delete response was invalid.", True),
        BranchDefinition(DEFECT, "The account, ad group, or keyword ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_AD_GROUPS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_AD_GROUPS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Microsoft Advertising returned the ad groups.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The ad group response was invalid.", True),
        BranchDefinition(DEFECT, "The account or campaign ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_AD_GROUP_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_AD_GROUP_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Microsoft Advertising returned the ad group.", False),
        BranchDefinition(NOT_FOUND, "No ad group has the requested ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The ad group response was invalid.", True),
        BranchDefinition(DEFECT, "The account, campaign, or ad group ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_AD_GROUP_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_AD_GROUP_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Microsoft Advertising created the ad group.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the create.", True),
        BranchDefinition(UNCERTAIN, "The ad group create outcome cannot be confirmed.", True),
        BranchDefinition(DEFECT, "The account, campaign, or name is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_AD_GROUP_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_AD_GROUP_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Microsoft Advertising updated the ad group.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "The update response was invalid.", True),
        BranchDefinition(DEFECT, "The account, campaign, ad group, or replacement is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_AD_GROUP_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_AD_GROUP_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Microsoft Advertising deleted the ad group.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the delete.", True),
        BranchDefinition(INVALID_RESPONSE, "The delete response was invalid.", True),
        BranchDefinition(DEFECT, "The account, campaign, or ad group ID is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_CAMPAIGN_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Microsoft Advertising returned the campaign.", False),
        BranchDefinition(NOT_FOUND, "The campaign is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Microsoft Advertising returned invalid campaign JSON.", True),
        BranchDefinition(DEFECT, "The ID or connection is invalid.", True),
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
        BranchDefinition(CREATED, "Microsoft Advertising returned the new campaign ID.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the campaign.", True),
        BranchDefinition(UNCERTAIN, "The create outcome could not be confirmed.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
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
        BranchDefinition(UPDATED, "Microsoft Advertising accepted the campaign changes.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the changes.", True),
        BranchDefinition(INVALID_RESPONSE, "Microsoft Advertising returned invalid update JSON.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Microsoft Advertising accepted the deletion.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Microsoft Advertising returned invalid deletion JSON.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_CAMPAIGNS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CAMPAIGNS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Microsoft Advertising returned the account's campaigns.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft Advertising conclusively rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Microsoft Advertising returned malformed or oversized campaign JSON.", True),
        BranchDefinition(DEFECT, "The account ID or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
