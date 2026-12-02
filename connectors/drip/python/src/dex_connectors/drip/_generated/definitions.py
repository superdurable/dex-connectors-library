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

CONNECTOR_ID = "drip"
PROVIDER = "drip"
LIST_CAMPAIGNS_OPERATION_ID = "listCampaigns"
GET_CAMPAIGN_OPERATION_ID = "getCampaign"
ACTIVATE_CAMPAIGN_OPERATION_ID = "activateCampaign"
PAUSE_CAMPAIGN_OPERATION_ID = "pauseCampaign"
LIST_CAMPAIGN_SUBSCRIBERS_OPERATION_ID = "listCampaignSubscribers"
LIST_SUBSCRIBER_CAMPAIGN_SUBSCRIPTIONS_OPERATION_ID = "listSubscriberCampaignSubscriptions"
SUBSCRIBE_TO_CAMPAIGN_OPERATION_ID = "subscribeToCampaign"
REMOVE_SUBSCRIBER_FROM_CAMPAIGN_OPERATION_ID = "removeSubscriberFromCampaign"
UNSUBSCRIBE_SUBSCRIBER_FROM_ALL_OPERATION_ID = "unsubscribeSubscriberFromAll"
LIST_ACCOUNTS_OPERATION_ID = "listAccounts"
GET_SUBSCRIBER_OPERATION_ID = "getSubscriber"
LIST_SUBSCRIBERS_OPERATION_ID = "listSubscribers"
UPSERT_SUBSCRIBER_OPERATION_ID = "upsertSubscriber"
DELETE_SUBSCRIBER_OPERATION_ID = "deleteSubscriber"
ACTIVE = "active"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PAUSED = "paused"
PROVIDER_REJECTED = "providerRejected"
REMOVED = "removed"
SUBSCRIBED = "subscribed"
UNCERTAIN = "uncertain"
UNSUBSCRIBED = "unsubscribed"
UPSERTED = "upserted"

LIST_CAMPAIGNS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CAMPAIGNS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Drip returned a campaign page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip conclusively denied campaign listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Drip returned malformed or oversized campaign data.", True),
        BranchDefinition(DEFECT, "Invalid account or list options or credentials.", True),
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
        BranchDefinition(FOUND, "Drip returned the campaign.", False),
        BranchDefinition(NOT_FOUND, "No campaign has this ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Drip conclusively denied campaign retrieval.", True),
        BranchDefinition(INVALID_RESPONSE, "Drip returned malformed or oversized campaign data.", True),
        BranchDefinition(DEFECT, "Invalid account or campaign ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

ACTIVATE_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ACTIVATE_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(ACTIVE, "The campaign is active.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip conclusively rejected activation.", True),
        BranchDefinition(DEFECT, "Invalid account or campaign ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

PAUSE_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PAUSE_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(PAUSED, "The campaign is paused.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip conclusively rejected pausing.", True),
        BranchDefinition(DEFECT, "Invalid account or campaign ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_CAMPAIGN_SUBSCRIBERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CAMPAIGN_SUBSCRIBERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Drip returned campaign subscribers.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip rejected the campaign subscriber listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Drip returned invalid campaign subscriber data.", True),
        BranchDefinition(DEFECT, "Campaign ID or list options are invalid or credentials are unavailable.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SUBSCRIBER_CAMPAIGN_SUBSCRIPTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBSCRIBER_CAMPAIGN_SUBSCRIPTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Drip returned campaign subscriptions.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip rejected subscription listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Drip returned invalid subscription data.", True),
        BranchDefinition(DEFECT, "Subscriber ID is invalid or credentials are unavailable.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SUBSCRIBE_TO_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SUBSCRIBE_TO_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(SUBSCRIBED, "Drip confirmed the subscription.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip conclusively rejected the subscription.", True),
        BranchDefinition(DEFECT, "Subscription input is invalid or credentials are unavailable.", True),
        BranchDefinition(UNCERTAIN, "The send cap was reached without confirmation.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

REMOVE_SUBSCRIBER_FROM_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_SUBSCRIBER_FROM_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "Drip confirmed removal.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip rejected removal.", True),
        BranchDefinition(INVALID_RESPONSE, "Drip returned invalid subscriber data.", True),
        BranchDefinition(DEFECT, "Subscriber or campaign ID is invalid or credentials are unavailable.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UNSUBSCRIBE_SUBSCRIBER_FROM_ALL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNSUBSCRIBE_SUBSCRIBER_FROM_ALL_OPERATION_ID),
    (
        BranchDefinition(UNSUBSCRIBED, "Drip confirmed global unsubscribe.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip rejected global unsubscribe.", True),
        BranchDefinition(INVALID_RESPONSE, "Drip returned invalid subscriber data.", True),
        BranchDefinition(DEFECT, "Subscriber identity is invalid or credentials are unavailable.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_ACCOUNTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACCOUNTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Drip returned accessible accounts.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Drip returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SUBSCRIBER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SUBSCRIBER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Drip returned the selected subscriber.", False),
        BranchDefinition(NOT_FOUND, "No active subscriber matches this ID or email in the selected account.", True),
        BranchDefinition(PROVIDER_REJECTED, "Drip conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Drip returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid input or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SUBSCRIBERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBSCRIBERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Drip returned a subscriber page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Drip returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid input or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPSERT_SUBSCRIBER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_SUBSCRIBER_OPERATION_ID),
    (
        BranchDefinition(UPSERTED, "Drip returned the created or updated subscriber.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Drip returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Invalid input or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SUBSCRIBER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SUBSCRIBER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Drip deleted the subscriber or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Drip conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Drip returned an oversized response.", True),
        BranchDefinition(DEFECT, "Invalid input or unavailable credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
