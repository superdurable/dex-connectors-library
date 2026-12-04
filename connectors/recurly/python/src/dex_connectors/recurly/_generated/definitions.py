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

CONNECTOR_ID = "recurly"
PROVIDER = "recurly"
LIST_INVOICES_OPERATION_ID = "listInvoices"
GET_INVOICE_OPERATION_ID = "getInvoice"
LIST_PLANS_OPERATION_ID = "listPlans"
GET_PLAN_OPERATION_ID = "getPlan"
CREATE_PLAN_OPERATION_ID = "createPlan"
RENAME_PLAN_OPERATION_ID = "renamePlan"
DELETE_PLAN_OPERATION_ID = "deletePlan"
LIST_SUBSCRIPTIONS_OPERATION_ID = "listSubscriptions"
GET_SUBSCRIPTION_OPERATION_ID = "getSubscription"
CANCEL_SUBSCRIPTION_OPERATION_ID = "cancelSubscription"
REACTIVATE_SUBSCRIPTION_OPERATION_ID = "reactivateSubscription"
LIST_ACCOUNTS_OPERATION_ID = "listAccounts"
SET_ACCOUNT_TIME_ZONE_OPERATION_ID = "setAccountTimeZone"
REACTIVATE_ACCOUNT_OPERATION_ID = "reactivateAccount"
CREATE_ACCOUNT_OPERATION_ID = "createAccount"
GET_ACCOUNT_OPERATION_ID = "getAccount"
CANCELLED = "cancelled"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REACTIVATED = "reactivated"
RENAMED = "renamed"
UPDATED = "updated"

LIST_INVOICES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_INVOICES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Recurly returned a page of invoices.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected invoice listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Recurly returned unusable invoice list data.", True),
        BranchDefinition(DEFECT, "Invalid page size or credentials.", True),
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
        BranchDefinition(FOUND, "Recurly returned the invoice.", False),
        BranchDefinition(NOT_FOUND, "The invoice was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected invoice lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Recurly returned unusable invoice data.", True),
        BranchDefinition(DEFECT, "Invalid ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PLANS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PLANS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Recurly returned a page of plans.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected plan listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Recurly returned unusable plan list data.", True),
        BranchDefinition(DEFECT, "Invalid page size or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PLAN_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PLAN_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Recurly returned the plan.", False),
        BranchDefinition(NOT_FOUND, "The plan was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected plan lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Recurly returned unusable plan data.", True),
        BranchDefinition(DEFECT, "Invalid ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_PLAN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PLAN_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Recurly created or confirmed the plan.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected plan creation.", True),
        BranchDefinition(DEFECT, "Invalid plan input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

RENAME_PLAN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, RENAME_PLAN_OPERATION_ID),
    (
        BranchDefinition(RENAMED, "Recurly renamed the plan.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected plan rename.", True),
        BranchDefinition(DEFECT, "Invalid plan ID or name or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PLAN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PLAN_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Recurly removed or confirmed the plan.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected plan deletion.", True),
        BranchDefinition(DEFECT, "Invalid plan ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_SUBSCRIPTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SUBSCRIPTIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Recurly returned a page of subscriptions.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected subscription listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Recurly returned unusable subscription list data.", True),
        BranchDefinition(DEFECT, "Invalid page size or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SUBSCRIPTION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SUBSCRIPTION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Recurly returned the subscription.", False),
        BranchDefinition(NOT_FOUND, "The subscription was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected subscription lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Recurly returned unusable subscription data.", True),
        BranchDefinition(DEFECT, "Invalid ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CANCEL_SUBSCRIPTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_SUBSCRIPTION_OPERATION_ID),
    (
        BranchDefinition(CANCELLED, "Recurly cancelled or confirmed the subscription.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected subscription cancellation.", True),
        BranchDefinition(DEFECT, "Invalid ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REACTIVATE_SUBSCRIPTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REACTIVATE_SUBSCRIPTION_OPERATION_ID),
    (
        BranchDefinition(REACTIVATED, "Recurly reactivated or confirmed the subscription.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected subscription reactivation.", True),
        BranchDefinition(DEFECT, "Invalid ID or credentials.", True),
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
        BranchDefinition(LISTED, "Recurly returned a page of accounts.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected account listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Recurly returned unusable account list data.", True),
        BranchDefinition(DEFECT, "Invalid account page size or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SET_ACCOUNT_TIME_ZONE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SET_ACCOUNT_TIME_ZONE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Recurly updated the account time zone.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected the account update.", True),
        BranchDefinition(DEFECT, "Invalid account ID or time zone or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REACTIVATE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REACTIVATE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(REACTIVATED, "Recurly reactivated or confirmed the account.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected account reactivation.", True),
        BranchDefinition(DEFECT, "Invalid account ID or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Recurly created or confirmed the account.", False),
        BranchDefinition(PROVIDER_REJECTED, "Recurly rejected account creation.", True),
        BranchDefinition(DEFECT, "Invalid code prefix or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_ACCOUNT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Recurly returned the account.", False),
        BranchDefinition(NOT_FOUND, "Recurly did not expose the account.", True),
        BranchDefinition(PROVIDER_REJECTED, "Recurly conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Recurly returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
