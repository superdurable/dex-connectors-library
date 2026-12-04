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

CONNECTOR_ID = "netlify"
PROVIDER = "netlify"
LIST_SITES_OPERATION_ID = "listSites"
LIST_DEPLOYS_OPERATION_ID = "listDeploys"
GET_SITE_OPERATION_ID = "getSite"
GET_DEPLOY_OPERATION_ID = "getDeploy"
DELETE_SITE_OPERATION_ID = "deleteSite"
CANCEL_DEPLOY_OPERATION_ID = "cancelDeploy"
CANCELLED = "cancelled"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"

LIST_SITES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_SITES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List sites visible to the Netlify token.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_DEPLOYS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DEPLOYS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List deploys for one Netlify site.", False),
        BranchDefinition(NOT_FOUND, "The requested resource does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_SITE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_SITE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The site was found.", False),
        BranchDefinition(NOT_FOUND, "The site was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_DEPLOY_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DEPLOY_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The deploy was found.", False),
        BranchDefinition(NOT_FOUND, "The deploy was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_SITE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_SITE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The site was deleted.", False),
        BranchDefinition(NOT_FOUND, "The site was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider rejected the request.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CANCEL_DEPLOY_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_DEPLOY_OPERATION_ID),
    (
        BranchDefinition(CANCELLED, "The deploy was cancelled.", False),
        BranchDefinition(NOT_FOUND, "The deploy was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
