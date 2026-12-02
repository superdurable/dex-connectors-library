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

CONNECTOR_ID = "sendgrid"
PROVIDER = "sendgrid"
GET_STATS_OPERATION_ID = "getStats"
LIST_TEMPLATES_OPERATION_ID = "listTemplates"
GET_CONTACT_OPERATION_ID = "getContact"
SEARCH_CONTACTS_OPERATION_ID = "searchContacts"
LIST_CONTACTS_OPERATION_ID = "listContacts"
UPSERT_CONTACT_OPERATION_ID = "upsertContact"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
GET_LIST_OPERATION_ID = "getList"
LIST_LISTS_OPERATION_ID = "listLists"
UPDATE_LIST_OPERATION_ID = "updateList"
DELETE_LIST_OPERATION_ID = "deleteList"
CREATE_LIST_OPERATION_ID = "createList"
SEND_MAIL_OPERATION_ID = "sendMail"
ACCEPTED = "accepted"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
QUEUED = "queued"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_STATS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_STATS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "SendGrid returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TEMPLATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TEMPLATES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "SendGrid returned the requested result.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The contact was returned.", False),
        BranchDefinition(NOT_FOUND, "No contact has that ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "SendGrid denied the request.", True),
        BranchDefinition(INVALID_RESPONSE, "SendGrid returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "SendGrid returned the bounded result set.", False),
        BranchDefinition(PROVIDER_REJECTED, "SendGrid denied or rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "SendGrid returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "SendGrid returned the recent contact sample.", False),
        BranchDefinition(PROVIDER_REJECTED, "SendGrid denied the read.", True),
        BranchDefinition(INVALID_RESPONSE, "SendGrid returned invalid contact JSON.", True),
        BranchDefinition(DEFECT, "Connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPSERT_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPSERT_CONTACT_OPERATION_ID),
    (
        BranchDefinition(QUEUED, "SendGrid accepted the contact import job.", False),
        BranchDefinition(PROVIDER_REJECTED, "SendGrid denied or rejected the contact.", True),
        BranchDefinition(INVALID_RESPONSE, "SendGrid returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(QUEUED, "SendGrid accepted the contact deletion job.", False),
        BranchDefinition(PROVIDER_REJECTED, "SendGrid denied or rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "SendGrid returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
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
        BranchDefinition(FOUND, "SendGrid returned the list.", False),
        BranchDefinition(NOT_FOUND, "No list has that ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "SendGrid denied the request.", True),
        BranchDefinition(INVALID_RESPONSE, "SendGrid returned invalid list data.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_LISTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_LISTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "SendGrid returned the requested page.", False),
        BranchDefinition(PROVIDER_REJECTED, "SendGrid denied the request.", True),
        BranchDefinition(INVALID_RESPONSE, "SendGrid returned an invalid page.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_LIST_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "SendGrid renamed the list.", False),
        BranchDefinition(NOT_FOUND, "No list has that ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "SendGrid denied or rejected the rename.", True),
        BranchDefinition(INVALID_RESPONSE, "SendGrid returned invalid list data.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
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
        BranchDefinition(DELETED, "SendGrid removed the list.", False),
        BranchDefinition(NOT_FOUND, "The list is already absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "SendGrid denied or rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "SendGrid returned an invalid response.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_LIST_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_LIST_OPERATION_ID),
    (
        BranchDefinition(CREATED, "SendGrid created or confirmed the list.", False),
        BranchDefinition(PROVIDER_REJECTED, "SendGrid denied or rejected creation.", True),
        BranchDefinition(UNCERTAIN, "A list create may have succeeded but could not be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_MAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_MAIL_OPERATION_ID),
    (
        BranchDefinition(ACCEPTED, "SendGrid accepted the email for delivery.", False),
        BranchDefinition(PROVIDER_REJECTED, "SendGrid rejected the sender, recipients, content, or authorization.", True),
        BranchDefinition(UNCERTAIN, "An email may have been accepted but the outcome cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Local mail input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)
