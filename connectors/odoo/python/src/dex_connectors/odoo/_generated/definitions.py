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

CONNECTOR_ID = "odoo"
PROVIDER = "odoo"
SEARCH_PARTNERS_OPERATION_ID = "searchPartners"
LIST_CONTACTS_OPERATION_ID = "listContacts"
GET_CONTACT_OPERATION_ID = "getContact"
CREATE_CONTACT_OPERATION_ID = "createContact"
UPDATE_CONTACT_OPERATION_ID = "updateContact"
DELETE_CONTACT_OPERATION_ID = "deleteContact"
LIST_OPPORTUNITIES_OPERATION_ID = "listOpportunities"
GET_OPPORTUNITY_OPERATION_ID = "getOpportunity"
CREATE_OPPORTUNITY_OPERATION_ID = "createOpportunity"
UPDATE_OPPORTUNITY_OPERATION_ID = "updateOpportunity"
DELETE_OPPORTUNITY_OPERATION_ID = "deleteOpportunity"
LIST_RECORDS_OPERATION_ID = "listRecords"
GET_RECORD_OPERATION_ID = "getRecord"
CREATE_RECORD_OPERATION_ID = "createRecord"
UPDATE_RECORD_OPERATION_ID = "updateRecord"
DELETE_RECORD_OPERATION_ID = "deleteRecord"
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

SEARCH_PARTNERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_PARTNERS_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Odoo returned a bounded list of matching company partners.", False),
        BranchDefinition(PROVIDER_REJECTED, "Odoo conclusively rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned malformed or oversized partner data.", True),
        BranchDefinition(DEFECT, "Local search input or connection credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Odoo returned a contact page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the contact list.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid contact data.", True),
        BranchDefinition(DEFECT, "Invalid page or credentials.", True),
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
        BranchDefinition(FOUND, "Odoo returned the contact.", False),
        BranchDefinition(NOT_FOUND, "Odoo did not find the contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid contact data.", True),
        BranchDefinition(DEFECT, "Invalid ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Odoo created the contact.", False),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the create.", True),
        BranchDefinition(DEFECT, "Invalid contact or credentials.", True),
        BranchDefinition(UNCERTAIN, "Contact creation may have succeeded but could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CONTACT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CONTACT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Odoo updated the contact.", False),
        BranchDefinition(NOT_FOUND, "Odoo did not find the contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid update data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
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
        BranchDefinition(DELETED, "Odoo deleted the contact.", False),
        BranchDefinition(NOT_FOUND, "Odoo did not find the contact.", True),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the delete.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid delete data.", True),
        BranchDefinition(DEFECT, "Invalid ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_OPPORTUNITIES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_OPPORTUNITIES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Odoo returned the opportunity outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid opportunity data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_OPPORTUNITY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Odoo returned the opportunity outcome.", False),
        BranchDefinition(NOT_FOUND, "Odoo did not find the opportunity.", True),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid opportunity data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Odoo returned the opportunity outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the request.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
        BranchDefinition(UNCERTAIN, "Odoo may have created the opportunity but it could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Odoo returned the opportunity outcome.", False),
        BranchDefinition(NOT_FOUND, "Odoo did not find the opportunity.", True),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid opportunity data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_OPPORTUNITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_OPPORTUNITY_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Odoo returned the opportunity outcome.", False),
        BranchDefinition(NOT_FOUND, "Odoo did not find the opportunity.", True),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid opportunity data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_RECORDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_RECORDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Odoo returned the selected record outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid record data.", True),
        BranchDefinition(DEFECT, "Invalid model fields or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_RECORD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_RECORD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Odoo returned the selected record outcome.", False),
        BranchDefinition(NOT_FOUND, "Odoo did not find the record.", True),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid record data.", True),
        BranchDefinition(DEFECT, "Invalid model fields or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_RECORD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Odoo returned the selected record outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the request.", True),
        BranchDefinition(DEFECT, "Invalid model fields or credentials.", True),
        BranchDefinition(UNCERTAIN, "Record creation may have succeeded but could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_RECORD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Odoo returned the selected record outcome.", False),
        BranchDefinition(NOT_FOUND, "Odoo did not find the record.", True),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid record data.", True),
        BranchDefinition(DEFECT, "Invalid model fields or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_RECORD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Odoo returned the selected record outcome.", False),
        BranchDefinition(NOT_FOUND, "Odoo did not find the record.", True),
        BranchDefinition(PROVIDER_REJECTED, "Odoo rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Odoo returned invalid record data.", True),
        BranchDefinition(DEFECT, "Invalid model fields or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
