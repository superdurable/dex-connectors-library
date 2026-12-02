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

CONNECTOR_ID = "braze"
PROVIDER = "braze"
GET_USER_PROFILE_OPERATION_ID = "getUserProfile"
UPDATE_USER_PROFILE_OPERATION_ID = "updateUserProfile"
DELETE_USER_PROFILE_OPERATION_ID = "deleteUserProfile"
LIST_CAMPAIGNS_OPERATION_ID = "listCampaigns"
LIST_CANVASES_OPERATION_ID = "listCanvases"
LIST_SEGMENTS_OPERATION_ID = "listSegments"
TRIGGER_CAMPAIGN_SEND_OPERATION_ID = "triggerCampaignSend"
TRIGGER_CANVAS_SEND_OPERATION_ID = "triggerCanvasSend"
ACCEPTED = "accepted"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SENT = "sent"
UNCERTAIN = "uncertain"

GET_USER_PROFILE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_PROFILE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Braze returned the user profile.", False),
        BranchDefinition(NOT_FOUND, "Braze returned no user for the external ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braze conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braze returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_USER_PROFILE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_USER_PROFILE_OPERATION_ID),
    (
        BranchDefinition(ACCEPTED, "Braze queued the profile update.", False),
        BranchDefinition(PROVIDER_REJECTED, "Braze conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Braze returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_USER_PROFILE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_USER_PROFILE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Braze queued the user deletion.", False),
        BranchDefinition(PROVIDER_REJECTED, "Braze conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Braze returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Braze returned campaign identities.", False),
        BranchDefinition(PROVIDER_REJECTED, "Braze conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braze returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CANVASES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CANVASES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Braze returned Canvas identities.", False),
        BranchDefinition(PROVIDER_REJECTED, "Braze conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braze returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SEGMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SEGMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Braze returned segment identities.", False),
        BranchDefinition(PROVIDER_REJECTED, "Braze conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braze returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

TRIGGER_CAMPAIGN_SEND_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRIGGER_CAMPAIGN_SEND_OPERATION_ID),
    (
        BranchDefinition(SENT, "Braze accepted the targeted campaign dispatch.", False),
        BranchDefinition(PROVIDER_REJECTED, "Braze conclusively rejected the dispatch.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The campaign may have been dispatched after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

TRIGGER_CANVAS_SEND_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRIGGER_CANVAS_SEND_OPERATION_ID),
    (
        BranchDefinition(SENT, "Braze accepted the targeted Canvas dispatch.", False),
        BranchDefinition(PROVIDER_REJECTED, "Braze conclusively rejected the dispatch.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The Canvas may have been dispatched after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
