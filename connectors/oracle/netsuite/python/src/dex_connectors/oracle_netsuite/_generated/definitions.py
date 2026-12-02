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

CONNECTOR_ID = "oracle-netsuite"
PROVIDER = "oracle-netsuite"
LIST_CUSTOMERS_OPERATION_ID = "listCustomers"
GET_CUSTOMER_OPERATION_ID = "getCustomer"
CREATE_CUSTOMER_OPERATION_ID = "createCustomer"
UPDATE_CUSTOMER_OPERATION_ID = "updateCustomer"
DELETE_CUSTOMER_OPERATION_ID = "deleteCustomer"
LIST_VENDORS_OPERATION_ID = "listVendors"
GET_VENDOR_OPERATION_ID = "getVendor"
CREATE_VENDOR_OPERATION_ID = "createVendor"
UPDATE_VENDOR_OPERATION_ID = "updateVendor"
DELETE_VENDOR_OPERATION_ID = "deleteVendor"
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

LIST_CUSTOMERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CUSTOMERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "NetSuite returned a page of customers.", False),
        BranchDefinition(PROVIDER_REJECTED, "NetSuite rejected the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "NetSuite returned an invalid list.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CUSTOMER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "NetSuite returned the customer.", False),
        BranchDefinition(NOT_FOUND, "No accessible customer has this internal ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Oracle NetSuite conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "NetSuite returned malformed or oversized customer JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "NetSuite created the customer.", False),
        BranchDefinition(UNCERTAIN, "Customer creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "NetSuite rejected customer creation.", True),
        BranchDefinition(DEFECT, "Customer input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "NetSuite updated the customer.", False),
        BranchDefinition(NOT_FOUND, "Customer is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "NetSuite rejected the update.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "NetSuite deleted the customer.", False),
        BranchDefinition(NOT_FOUND, "Customer is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "NetSuite rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_VENDORS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_VENDORS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "NetSuite returned a page of vendors.", False),
        BranchDefinition(PROVIDER_REJECTED, "NetSuite rejected the listing.", True),
        BranchDefinition(INVALID_RESPONSE, "NetSuite returned an invalid list.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_VENDOR_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_VENDOR_OPERATION_ID),
    (
        BranchDefinition(FOUND, "NetSuite returned the vendor.", False),
        BranchDefinition(NOT_FOUND, "No accessible vendor has this internal ID.", True),
        BranchDefinition(PROVIDER_REJECTED, "Oracle NetSuite conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "NetSuite returned malformed or oversized vendor JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_VENDOR_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_VENDOR_OPERATION_ID),
    (
        BranchDefinition(CREATED, "NetSuite created the vendor.", False),
        BranchDefinition(UNCERTAIN, "Vendor creation may have succeeded but cannot be confirmed.", True),
        BranchDefinition(PROVIDER_REJECTED, "NetSuite rejected vendor creation.", True),
        BranchDefinition(DEFECT, "Vendor input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_VENDOR_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_VENDOR_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "NetSuite updated the vendor.", False),
        BranchDefinition(NOT_FOUND, "Vendor is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "NetSuite rejected the update.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_VENDOR_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_VENDOR_OPERATION_ID),
    (
        BranchDefinition(DELETED, "NetSuite deleted the vendor.", False),
        BranchDefinition(NOT_FOUND, "Vendor is absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "NetSuite rejected the deletion.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
