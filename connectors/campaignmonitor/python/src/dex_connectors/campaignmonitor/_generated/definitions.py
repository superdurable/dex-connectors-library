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

CONNECTOR_ID = "campaignmonitor"
PROVIDER = "campaignmonitor"
LIST_CAMPAIGNS_OPERATION_ID = "listCampaigns"
GET_CAMPAIGN_SUMMARY_OPERATION_ID = "getCampaignSummary"
CREATE_DRAFT_CAMPAIGN_OPERATION_ID = "createDraftCampaign"
SEND_CAMPAIGN_OPERATION_ID = "sendCampaign"
SEND_CAMPAIGN_PREVIEW_OPERATION_ID = "sendCampaignPreview"
UNSCHEDULE_CAMPAIGN_OPERATION_ID = "unscheduleCampaign"
DELETE_CAMPAIGN_OPERATION_ID = "deleteCampaign"
LIST_SEGMENTS_OPERATION_ID = "listSegments"
GET_SEGMENT_OPERATION_ID = "getSegment"
CREATE_SEGMENT_OPERATION_ID = "createSegment"
UPDATE_SEGMENT_OPERATION_ID = "updateSegment"
DELETE_SEGMENT_OPERATION_ID = "deleteSegment"
GET_LIST_OPERATION_ID = "getList"
CREATE_LIST_OPERATION_ID = "createList"
UPDATE_LIST_OPERATION_ID = "updateList"
DELETE_LIST_OPERATION_ID = "deleteList"
LIST_SUBSCRIBERS_OPERATION_ID = "listSubscribers"
LIST_SUBSCRIBER_LISTS_OPERATION_ID = "listSubscriberLists"
GET_SUBSCRIBER_OPERATION_ID = "getSubscriber"
UPSERT_SUBSCRIBER_OPERATION_ID = "upsertSubscriber"
UPDATE_SUBSCRIBER_OPERATION_ID = "updateSubscriber"
DELETE_SUBSCRIBER_OPERATION_ID = "deleteSubscriber"
UNSUBSCRIBE_SUBSCRIBER_OPERATION_ID = "unsubscribeSubscriber"
LIST_CLIENTS_OPERATION_ID = "listClients"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SAVED = "saved"
SENT = "sent"
UNCERTAIN = "uncertain"
UNSCHEDULED = "unscheduled"
UNSUBSCRIBED = "unsubscribed"
UPDATED = "updated"

LIST_CAMPAIGNS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CAMPAIGNS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Campaign Monitor returned the campaigns.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CAMPAIGN_SUMMARY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CAMPAIGN_SUMMARY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Campaign Monitor returned the summary.", False),
        BranchDefinition(NOT_FOUND, "Campaign Monitor did not find the campaign.", True),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_DRAFT_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DRAFT_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Campaign Monitor created the draft.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected draft creation.", True),
        BranchDefinition(UNCERTAIN, "A draft may have been created but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(SENT, "Campaign Monitor accepted the campaign send.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the send.", True),
        BranchDefinition(UNCERTAIN, "The campaign may have sent but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_CAMPAIGN_PREVIEW_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_CAMPAIGN_PREVIEW_OPERATION_ID),
    (
        BranchDefinition(SENT, "Campaign Monitor accepted the preview.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the preview.", True),
        BranchDefinition(UNCERTAIN, "A preview may have sent but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UNSCHEDULE_CAMPAIGN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNSCHEDULE_CAMPAIGN_OPERATION_ID),
    (
        BranchDefinition(UNSCHEDULED, "Campaign Monitor unscheduled the campaign.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected unscheduling.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned an oversized response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Campaign Monitor deleted the campaign.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned an oversized response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_SEGMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SEGMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Campaign Monitor returned the list's segments.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected segment discovery.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SEGMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Campaign Monitor returned the segment.", False),
        BranchDefinition(NOT_FOUND, "Campaign Monitor did not find the segment.", True),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_SEGMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Campaign Monitor created the segment.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected segment creation.", True),
        BranchDefinition(UNCERTAIN, "A segment may have been created but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_SEGMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Campaign Monitor updated the segment.", False),
        BranchDefinition(NOT_FOUND, "Campaign Monitor did not find the segment.", True),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned an oversized response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SEGMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SEGMENT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Campaign Monitor deleted the segment.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned an oversized response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_LIST_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_LIST_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Campaign Monitor returned the list.", False),
        BranchDefinition(NOT_FOUND, "Campaign Monitor did not find the list.", True),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_LIST_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Campaign Monitor created the list.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected list creation.", True),
        BranchDefinition(UNCERTAIN, "A list may have been created but cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_LIST_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Campaign Monitor updated the list.", False),
        BranchDefinition(NOT_FOUND, "Campaign Monitor did not find the list.", True),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned an oversized response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_LIST_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Campaign Monitor deleted the list.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned an oversized response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_SUBSCRIBERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBSCRIBERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Campaign Monitor returned a subscriber page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the page lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SUBSCRIBER_LISTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBSCRIBER_LISTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Campaign Monitor returned the client's lists.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the list lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Campaign Monitor returned the subscriber.", False),
        BranchDefinition(NOT_FOUND, "Campaign Monitor did not find the subscriber.", True),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(SAVED, "Campaign Monitor queued the subscriber upsert.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the upsert.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_SUBSCRIBER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SUBSCRIBER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Campaign Monitor updated the subscriber.", False),
        BranchDefinition(NOT_FOUND, "Campaign Monitor did not find the subscriber.", True),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Campaign Monitor accepted the deletion.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned an oversized response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UNSUBSCRIBE_SUBSCRIBER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UNSUBSCRIBE_SUBSCRIBER_OPERATION_ID),
    (
        BranchDefinition(UNSUBSCRIBED, "Campaign Monitor accepted the unsubscribe.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor rejected the unsubscribe.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned an unexpected or oversized response.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_CLIENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CLIENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Campaign Monitor returned the account's clients.", False),
        BranchDefinition(PROVIDER_REJECTED, "Campaign Monitor conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Campaign Monitor returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
