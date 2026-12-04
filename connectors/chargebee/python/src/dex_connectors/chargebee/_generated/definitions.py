# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "chargebee"
PROVIDER = "chargebee"
GET_SUBSCRIPTION_OPERATION_ID = "getSubscription"
LIST_SUBSCRIPTIONS_OPERATION_ID = "listSubscriptions"
GET_CUSTOMER_OPERATION_ID = "getCustomer"
LIST_CUSTOMERS_OPERATION_ID = "listCustomers"
GET_INVOICE_OPERATION_ID = "getInvoice"
LIST_INVOICES_OPERATION_ID = "listInvoices"
GET_EVENT_OPERATION_ID = "getEvent"
LIST_EVENTS_OPERATION_ID = "listEvents"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

GET_SUBSCRIPTION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SUBSCRIPTION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Chargebee returned the subscription.", False),
        BranchDefinition(NOT_FOUND, "Chargebee did not expose the subscription.", True),
        BranchDefinition(PROVIDER_REJECTED, "Chargebee conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Chargebee returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_SUBSCRIPTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBSCRIPTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Chargebee returned a subscription page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Chargebee rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Chargebee returned invalid JSON.", True),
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
        BranchDefinition(FOUND, "Chargebee returned the customer.", False),
        BranchDefinition(NOT_FOUND, "Chargebee did not find the customer.", True),
        BranchDefinition(PROVIDER_REJECTED, "Chargebee rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Chargebee returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CUSTOMERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CUSTOMERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Chargebee returned a customer page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Chargebee rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Chargebee returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_INVOICE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_INVOICE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Chargebee returned the invoice.", False),
        BranchDefinition(NOT_FOUND, "Chargebee did not find the invoice.", True),
        BranchDefinition(PROVIDER_REJECTED, "Chargebee rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Chargebee returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_INVOICES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INVOICES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Chargebee returned an invoice page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Chargebee rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Chargebee returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_EVENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_EVENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Chargebee returned the event.", False),
        BranchDefinition(NOT_FOUND, "Chargebee did not find a recent event.", True),
        BranchDefinition(PROVIDER_REJECTED, "Chargebee rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Chargebee returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_EVENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_EVENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Chargebee returned an event page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Chargebee rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Chargebee returned invalid JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
