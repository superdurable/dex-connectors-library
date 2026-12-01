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

CONNECTOR_ID = "microsoft-dynamics-365-sales"
PROVIDER = "microsoft-dynamics-365-sales"
FIND_CONTACT_OPERATION_ID = "findContact"
LIST_ACCOUNTS_OPERATION_ID = "listAccounts"
GET_ACCOUNT_OPERATION_ID = "getAccount"
CREATE_ACCOUNT_OPERATION_ID = "createAccount"
UPDATE_ACCOUNT_OPERATION_ID = "updateAccount"
DELETE_ACCOUNT_OPERATION_ID = "deleteAccount"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
MISSING = "missing"
MULTIPLE_MATCHES = "multipleMatches"
PROVIDER_REJECTED = "providerRejected"
UPDATED = "updated"

FIND_CONTACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, FIND_CONTACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Exactly one contact matched the email.", False),
        BranchDefinition(MISSING, "No contact matched the email.", True),
        BranchDefinition(MULTIPLE_MATCHES, "More than one contact matched the email.", True),
        BranchDefinition(PROVIDER_REJECTED, "Entra or Dataverse conclusively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Entra or Dataverse returned invalid or oversized JSON.", True),
        BranchDefinition(DEFECT, "The configuration, credentials, or email is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ACCOUNTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ACCOUNTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Dataverse returned account identities.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Microsoft returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The page size or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ACCOUNT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Dataverse returned the account.", False),
        BranchDefinition(MISSING, "The account ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Microsoft returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The account ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Dataverse created the account.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft rejected account creation.", True),
        BranchDefinition(INVALID_RESPONSE, "Microsoft returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The name or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Dataverse updated the account name.", False),
        BranchDefinition(MISSING, "The account ID does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft rejected the update.", True),
        BranchDefinition(DEFECT, "The account ID, name, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ACCOUNT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ACCOUNT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Dataverse deleted the account or it was already absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Microsoft rejected the deletion.", True),
        BranchDefinition(DEFECT, "The account ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
