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

CONNECTOR_ID = "deel"
PROVIDER = "deel"
GET_CONTRACT_OPERATION_ID = "getContract"
LIST_CONTRACTS_OPERATION_ID = "listContracts"
LIST_CONTRACT_TASKS_OPERATION_ID = "listContractTasks"
LIST_CONTRACT_AMENDMENTS_OPERATION_ID = "listContractAmendments"
LIST_TERMINATION_REASONS_OPERATION_ID = "listTerminationReasons"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

GET_CONTRACT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTRACT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Deel returned the contract.", False),
        BranchDefinition(NOT_FOUND, "Deel did not expose the contract.", True),
        BranchDefinition(PROVIDER_REJECTED, "Deel conclusively rejected the lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Deel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTRACTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTRACTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Deel returned a contract page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Deel rejected the list request.", True),
        BranchDefinition(INVALID_RESPONSE, "Deel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTRACT_TASKS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTRACT_TASKS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Deel returned contract tasks.", False),
        BranchDefinition(NOT_FOUND, "Deel did not expose the contract.", True),
        BranchDefinition(PROVIDER_REJECTED, "Deel rejected the task request.", True),
        BranchDefinition(INVALID_RESPONSE, "Deel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTRACT_AMENDMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTRACT_AMENDMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Deel returned an amendment page.", False),
        BranchDefinition(NOT_FOUND, "Deel did not expose the contract.", True),
        BranchDefinition(PROVIDER_REJECTED, "Deel rejected the amendment request.", True),
        BranchDefinition(INVALID_RESPONSE, "Deel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TERMINATION_REASONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TERMINATION_REASONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Deel returned termination reasons.", False),
        BranchDefinition(PROVIDER_REJECTED, "Deel rejected the reason request.", True),
        BranchDefinition(INVALID_RESPONSE, "Deel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
