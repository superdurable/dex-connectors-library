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

CONNECTOR_ID = "google-tag-manager"
PROVIDER = "google-tag-manager"
GET_TAG_OPERATION_ID = "getTag"
LIST_TRIGGERS_OPERATION_ID = "listTriggers"
GET_TRIGGER_OPERATION_ID = "getTrigger"
LIST_VARIABLES_OPERATION_ID = "listVariables"
GET_VARIABLE_OPERATION_ID = "getVariable"
LIST_FOLDERS_OPERATION_ID = "listFolders"
GET_FOLDER_OPERATION_ID = "getFolder"
LIST_TEMPLATES_OPERATION_ID = "listTemplates"
GET_TEMPLATE_OPERATION_ID = "getTemplate"
LIST_ENVIRONMENTS_OPERATION_ID = "listEnvironments"
GET_ENVIRONMENT_OPERATION_ID = "getEnvironment"
GET_VERSION_OPERATION_ID = "getVersion"
GET_ACCOUNT_OPERATION_ID = "getAccount"
GET_CONTAINER_OPERATION_ID = "getContainer"
LIST_WORKSPACES_OPERATION_ID = "listWorkspaces"
GET_WORKSPACE_OPERATION_ID = "getWorkspace"
LIST_ACCOUNTS_OPERATION_ID = "listAccounts"
LIST_CONTAINERS_OPERATION_ID = "listContainers"
LIST_TAGS_OPERATION_ID = "listTags"
DEFECT = "defect"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
PROVIDER_REJECTED = "providerRejected"

GET_TAG_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TAG_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the resource.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TRIGGERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TRIGGERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned a resource page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TRIGGER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TRIGGER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the resource.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_VARIABLES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_VARIABLES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned a resource page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_VARIABLE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_VARIABLE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the resource.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_FOLDERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_FOLDERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned a resource page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_FOLDER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_FOLDER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the resource.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TEMPLATES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TEMPLATES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned a resource page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TEMPLATE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TEMPLATE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the resource.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_ENVIRONMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ENVIRONMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned a resource page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ENVIRONMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ENVIRONMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the resource.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_VERSION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_VERSION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the resource.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The resource path or connection credentials are invalid.", True),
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
        BranchDefinition(FOUND, "Google returned the account.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the account lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized account JSON.", True),
        BranchDefinition(DEFECT, "The account path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_CONTAINER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CONTAINER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the container.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the container lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized container JSON.", True),
        BranchDefinition(DEFECT, "The container path or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_WORKSPACES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_WORKSPACES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned a workspace page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the workspace list.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized workspace JSON.", True),
        BranchDefinition(DEFECT, "The container path, page token, or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_WORKSPACE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_WORKSPACE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Google returned the workspace.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the workspace lookup.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized workspace JSON.", True),
        BranchDefinition(DEFECT, "The workspace path or connection credentials are invalid.", True),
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
        BranchDefinition(LISTED, "Google returned an account page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized account JSON.", True),
        BranchDefinition(DEFECT, "Local page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_CONTAINERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_CONTAINERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned a container page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized container JSON.", True),
        BranchDefinition(DEFECT, "Local account or page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_TAGS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TAGS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Google returned a tag page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Google definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Google returned malformed or oversized tag JSON.", True),
        BranchDefinition(DEFECT, "Local workspace or page input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
