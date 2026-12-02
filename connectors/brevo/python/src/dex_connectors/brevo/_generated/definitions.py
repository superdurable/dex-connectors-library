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

CONNECTOR_ID = "brevo"
PROVIDER = "brevo"
CREATE_CONTACT_OPERATION_ID = "createContact"
LIST_CONTACTS_OPERATION_ID = "listContacts"
UPDATE_CONTACT_OPERATION_ID = "updateContact"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
LIST_ATTRIBUTES_OPERATION_ID = "listAttributes"
CREATE_ATTRIBUTE_OPERATION_ID = "createAttribute"
UPDATE_ATTRIBUTE_OPERATION_ID = "updateAttribute"
DELETE_ATTRIBUTE_OPERATION_ID = "deleteAttribute"
LIST_SENDERS_OPERATION_ID = "listSenders"
CREATE_SENDER_OPERATION_ID = "createSender"
UPDATE_SENDER_OPERATION_ID = "updateSender"
DELETE_SENDER_OPERATION_ID = "deleteSender"
SEND_EMAIL_OPERATION_ID = "sendEmail"
SEND_TEMPLATE_EMAIL_OPERATION_ID = "sendTemplateEmail"
CREATE_OR_UPDATE_CONTACT_OPERATION_ID = "createOrUpdateContact"
GET_CONTACT_OPERATION_ID = "getContact"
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
UPDATED = "updated"

CREATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Brevo created the contact.", False),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the contact.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The contact may have been created after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LIST_CONTACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Brevo completed the operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Brevo returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Brevo completed the operation.", False),
        BranchDefinition(NOT_FOUND, "Brevo did not find the contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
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
        BranchDefinition(DELETED, "Brevo completed the operation.", False),
        BranchDefinition(NOT_FOUND, "Brevo did not find the contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_ATTRIBUTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ATTRIBUTES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Brevo completed the operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Brevo returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_ATTRIBUTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ATTRIBUTE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Brevo created the attribute.", False),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the attribute.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The attribute may have been created after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_ATTRIBUTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ATTRIBUTE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Brevo updated the attribute.", False),
        BranchDefinition(NOT_FOUND, "Brevo did not find the attribute.", True),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ATTRIBUTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ATTRIBUTE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Brevo deleted the attribute.", False),
        BranchDefinition(NOT_FOUND, "Brevo did not find the attribute.", True),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_SENDERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SENDERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Brevo completed the operation.", False),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Brevo returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_SENDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_SENDER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Brevo created the sender.", False),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the sender.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The sender may have been created after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_SENDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SENDER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Brevo updated the sender.", False),
        BranchDefinition(NOT_FOUND, "Brevo did not find the sender.", True),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_SENDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SENDER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Brevo deleted the sender.", False),
        BranchDefinition(NOT_FOUND, "Brevo did not find the sender.", True),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_EMAIL_OPERATION_ID),
    (
        BranchDefinition(SENT, "Brevo accepted the transactional email.", False),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the email.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The email may have been sent after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEND_TEMPLATE_EMAIL_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_TEMPLATE_EMAIL_OPERATION_ID),
    (
        BranchDefinition(SENT, "Brevo accepted the template email.", False),
        BranchDefinition(PROVIDER_REJECTED, "Brevo conclusively rejected the email.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The email may have been sent after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_OR_UPDATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_OR_UPDATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(SAVED, "Brevo created or updated the contact.", False),
        BranchDefinition(PROVIDER_REJECTED, "Brevo rejected the contact or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "Brevo returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Brevo returned the contact.", False),
        BranchDefinition(NOT_FOUND, "No contact has that email.", True),
        BranchDefinition(PROVIDER_REJECTED, "Brevo rejected the request or credentials.", True),
        BranchDefinition(INVALID_RESPONSE, "Brevo returned malformed or oversized data.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
