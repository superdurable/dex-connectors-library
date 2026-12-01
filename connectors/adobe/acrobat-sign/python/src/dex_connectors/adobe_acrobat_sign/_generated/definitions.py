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

CONNECTOR_ID = "adobe-acrobat-sign"
PROVIDER = "adobe-acrobat-sign"
CANCEL_AGREEMENT_OPERATION_ID = "cancelAgreement"
CREATE_AGREEMENT_REMINDER_OPERATION_ID = "createAgreementReminder"
GET_AGREEMENT_OPERATION_ID = "getAgreement"
LIST_AGREEMENTS_OPERATION_ID = "listAgreements"
UPDATE_AGREEMENT_VISIBILITY_OPERATION_ID = "updateAgreementVisibility"
CANCELLED = "cancelled"
CREATED = "created"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
UNCERTAIN = "uncertain"
UPDATED = "updated"

CANCEL_AGREEMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_AGREEMENT_OPERATION_ID),
    (
        BranchDefinition(CANCELLED, "The agreement is cancelled or was already cancelled.", False),
        BranchDefinition(NOT_FOUND, "Acrobat Sign did not expose the agreement.", True),
        BranchDefinition(PROVIDER_REJECTED, "Acrobat Sign refused cancellation of this agreement.", True),
        BranchDefinition(INVALID_RESPONSE, "Acrobat Sign returned malformed or unsafe metadata.", True),
        BranchDefinition(DEFECT, "The agreement ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_AGREEMENT_REMINDER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_AGREEMENT_REMINDER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Acrobat Sign created the reminder.", False),
        BranchDefinition(PROVIDER_REJECTED, "Acrobat Sign conclusively rejected the reminder.", True),
        BranchDefinition(UNCERTAIN, "The reminder may have been created but could not be confirmed.", True),
        BranchDefinition(DEFECT, "The agreement or participant IDs are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

GET_AGREEMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_AGREEMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Acrobat Sign returned the agreement.", False),
        BranchDefinition(NOT_FOUND, "Acrobat Sign did not expose the agreement.", True),
        BranchDefinition(PROVIDER_REJECTED, "Acrobat Sign conclusively rejected discovery or lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Acrobat Sign returned malformed, unsafe, or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_AGREEMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_AGREEMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Acrobat Sign returned the agreement page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Acrobat Sign conclusively rejected discovery or listing.", True),
        BranchDefinition(INVALID_RESPONSE, "Acrobat Sign returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_AGREEMENT_VISIBILITY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_AGREEMENT_VISIBILITY_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Acrobat Sign set the requested agreement visibility.", False),
        BranchDefinition(NOT_FOUND, "Acrobat Sign did not expose the agreement.", True),
        BranchDefinition(PROVIDER_REJECTED, "Acrobat Sign conclusively rejected the visibility change.", True),
        BranchDefinition(INVALID_RESPONSE, "Acrobat Sign returned an unsafe discovery response.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
