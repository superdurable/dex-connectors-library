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

CONNECTOR_ID = "onespan-sign"
PROVIDER = "onespan-sign"
GET_PACKAGE_OPERATION_ID = "getPackage"
LIST_PACKAGES_OPERATION_ID = "listPackages"
CREATE_DRAFT_PACKAGE_OPERATION_ID = "createDraftPackage"
UPDATE_PACKAGE_NAME_OPERATION_ID = "updatePackageName"
SEND_PACKAGE_OPERATION_ID = "sendPackage"
TRASH_PACKAGE_OPERATION_ID = "trashPackage"
DELETE_PACKAGE_OPERATION_ID = "deletePackage"
LIST_SIGNER_ROLES_OPERATION_ID = "listSignerRoles"
GET_SIGNER_ROLE_OPERATION_ID = "getSignerRole"
ADD_SIGNER_OPERATION_ID = "addSigner"
UPDATE_SIGNER_OPERATION_ID = "updateSigner"
REMOVE_SIGNER_OPERATION_ID = "removeSigner"
ADDED = "added"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REMOVED = "removed"
SENT = "sent"
TRASHED = "trashed"
UNCERTAIN = "uncertain"
UPDATED = "updated"

GET_PACKAGE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PACKAGE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "OneSpan Sign returned the package.", False),
        BranchDefinition(NOT_FOUND, "OneSpan Sign did not expose the package.", True),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "OneSpan Sign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_PACKAGES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PACKAGES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "OneSpan Sign returned the package outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "OneSpan Sign returned invalid package data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_DRAFT_PACKAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DRAFT_PACKAGE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "OneSpan Sign returned the package outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign rejected the request.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
        BranchDefinition(UNCERTAIN, "Package outcome may be committed but could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_PACKAGE_NAME_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PACKAGE_NAME_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "OneSpan Sign returned the package outcome.", False),
        BranchDefinition(NOT_FOUND, "OneSpan Sign did not find the package.", True),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "OneSpan Sign returned invalid package data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEND_PACKAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, SEND_PACKAGE_OPERATION_ID),
    (
        BranchDefinition(SENT, "OneSpan Sign returned the package outcome.", False),
        BranchDefinition(NOT_FOUND, "OneSpan Sign did not find the package.", True),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign rejected the request.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
        BranchDefinition(UNCERTAIN, "Package outcome may be committed but could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

TRASH_PACKAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, TRASH_PACKAGE_OPERATION_ID),
    (
        BranchDefinition(TRASHED, "OneSpan Sign returned the package outcome.", False),
        BranchDefinition(NOT_FOUND, "OneSpan Sign did not find the package.", True),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "OneSpan Sign returned invalid package data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PACKAGE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PACKAGE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "OneSpan Sign returned the package outcome.", False),
        BranchDefinition(NOT_FOUND, "OneSpan Sign did not find the package.", True),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "OneSpan Sign returned invalid package data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_SIGNER_ROLES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SIGNER_ROLES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "OneSpan Sign returned the signer role outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign rejected the signer role request.", True),
        BranchDefinition(INVALID_RESPONSE, "OneSpan Sign returned invalid role data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SIGNER_ROLE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SIGNER_ROLE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "OneSpan Sign returned the signer role outcome.", False),
        BranchDefinition(NOT_FOUND, "OneSpan Sign did not find the signer role.", True),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign rejected the signer role request.", True),
        BranchDefinition(INVALID_RESPONSE, "OneSpan Sign returned invalid role data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

ADD_SIGNER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_SIGNER_OPERATION_ID),
    (
        BranchDefinition(ADDED, "OneSpan Sign returned the signer role outcome.", False),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign rejected the signer role request.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
        BranchDefinition(UNCERTAIN, "Signer addition may have succeeded but could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_SIGNER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_SIGNER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "OneSpan Sign returned the signer role outcome.", False),
        BranchDefinition(NOT_FOUND, "OneSpan Sign did not find the signer role.", True),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign rejected the signer role request.", True),
        BranchDefinition(INVALID_RESPONSE, "OneSpan Sign returned invalid role data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMOVE_SIGNER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_SIGNER_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "OneSpan Sign returned the signer role outcome.", False),
        BranchDefinition(NOT_FOUND, "OneSpan Sign did not find the signer role.", True),
        BranchDefinition(PROVIDER_REJECTED, "OneSpan Sign rejected the signer role request.", True),
        BranchDefinition(INVALID_RESPONSE, "OneSpan Sign returned invalid role data.", True),
        BranchDefinition(DEFECT, "Invalid input or credentials.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
