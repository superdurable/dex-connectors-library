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
    TriggerDefinition,
    TriggerRef,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "hubspot"
PROVIDER = "hubspot"
SEARCH_OBJECTS_OPERATION_ID = "searchObjects"
GET_OBJECT_OPERATION_ID = "getObject"
UPSERT_OBJECT_OPERATION_ID = "upsertObject"
UPDATE_OBJECT_OPERATION_ID = "updateObject"
CREATE_OBJECT_OPERATION_ID = "createObject"
DELETE_OBJECT_OPERATION_ID = "deleteObject"
CONFLICT = "conflict"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
SEARCHED = "searched"
UNCERTAIN = "uncertain"
UPDATED = "updated"
UPSERTED = "upserted"

SEARCH_OBJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_OBJECTS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "HubSpot returned one bounded page of matching records; the page may be empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "HubSpot conclusively rejected the search, such as an unknown property, a missing scope, a rejected token, or an exhausted daily limit.", True),
        BranchDefinition(INVALID_RESPONSE, "HubSpot returned an invalid or oversized search response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_OBJECT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_OBJECT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The record exists and was returned.", False),
        BranchDefinition(NOT_FOUND, "No unarchived record of that object type has the record ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "HubSpot conclusively rejected the read, such as an unknown property, a missing scope, a rejected token, or an exhausted daily limit.", True),
        BranchDefinition(INVALID_RESPONSE, "HubSpot returned an invalid or oversized record response.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPSERT_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_OBJECT_OPERATION_ID),
    (
        BranchDefinition(UPSERTED, "HubSpot created the record or updated the record that owns the unique value.", False),
        BranchDefinition(CONFLICT, "HubSpot reports with a documented CONFLICT, in its batch answer or in a second HTTP 409, that the properties conflict with another record, such as an email that another contact already owns; a 409 without that category is retried.", True),
        BranchDefinition(PROVIDER_REJECTED, "HubSpot conclusively rejected the upsert, such as an invalid property value, a property that is not unique, a missing scope, a rejected token, or an exhausted daily limit.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and no longer selected: an invalid or oversized upsert response now retries, because repeating the upsert is safe.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_OBJECT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "HubSpot updated the record and returned it.", False),
        BranchDefinition(NOT_FOUND, "No unarchived record of that object type has the record ID.", True),
        BranchDefinition(CONFLICT, "HubSpot answered 409 with its documented CONFLICT category: the properties conflict with another record, such as an email that another contact already owns.", True),
        BranchDefinition(PROVIDER_REJECTED, "HubSpot conclusively rejected the update, such as an invalid property value, a missing scope, a rejected token, or an exhausted daily limit.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and no longer selected: an invalid or oversized update response now retries, because setting the same values again is safe.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_OBJECT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "HubSpot created the CRM record.", False),
        BranchDefinition(CONFLICT, "A unique property conflicts with an existing record.", True),
        BranchDefinition(PROVIDER_REJECTED, "HubSpot conclusively rejected the create.", True),
        BranchDefinition(DEFECT, "The local input or connection is invalid.", True),
        BranchDefinition(UNCERTAIN, "A bounded create could not be confirmed after its send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DELETE_OBJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_OBJECT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The record is archived or was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "HubSpot conclusively rejected the archive.", True),
        BranchDefinition(DEFECT, "The local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CRM_OBJECT_CHANGED_TRIGGER_DEFINITION = TriggerDefinition(
    trigger=TriggerRef(connector_id=CONNECTOR_ID, trigger_name="crmObjectChanged"),
    description="Receive each HubSpot contact, company, or deal of one object type that is created or changed, read by polling CRM search on the last-modified date; the first run records a baseline and delivers no existing records.",
)
