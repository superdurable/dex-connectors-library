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

CONNECTOR_ID = "vercel"
PROVIDER = "vercel"
LIST_DEPLOYMENTS_OPERATION_ID = "listDeployments"
GET_DEPLOYMENT_OPERATION_ID = "getDeployment"
CANCEL_DEPLOYMENT_OPERATION_ID = "cancelDeployment"
DELETE_DEPLOYMENT_OPERATION_ID = "deleteDeployment"
LIST_PROJECTS_OPERATION_ID = "listProjects"
GET_PROJECT_OPERATION_ID = "getProject"
CREATE_PROJECT_OPERATION_ID = "createProject"
UPDATE_PROJECT_OPERATION_ID = "updateProject"
DELETE_PROJECT_OPERATION_ID = "deleteProject"
LIST_PROJECT_DOMAINS_OPERATION_ID = "listProjectDomains"
GET_PROJECT_DOMAIN_OPERATION_ID = "getProjectDomain"
ADD_PROJECT_DOMAIN_OPERATION_ID = "addProjectDomain"
UPDATE_PROJECT_DOMAIN_OPERATION_ID = "updateProjectDomain"
REMOVE_PROJECT_DOMAIN_OPERATION_ID = "removeProjectDomain"
VERIFY_PROJECT_DOMAIN_OPERATION_ID = "verifyProjectDomain"
ADDED = "added"
CANCELED = "canceled"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REMOVED = "removed"
UNCERTAIN = "uncertain"
UPDATED = "updated"
VERIFIED = "verified"

LIST_DEPLOYMENTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DEPLOYMENTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List deployments visible to a personal account or team.", False),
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

GET_DEPLOYMENT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DEPLOYMENT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Read a deployment by Vercel deployment ID or hostname.", False),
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

CANCEL_DEPLOYMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CANCEL_DEPLOYMENT_OPERATION_ID),
    (
        BranchDefinition(CANCELED, "Vercel accepted the cancellation.", False),
        BranchDefinition(NOT_FOUND, "The deployment does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Vercel conclusively rejected cancellation.", True),
        BranchDefinition(INVALID_RESPONSE, "Vercel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The deployment ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_DEPLOYMENT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_DEPLOYMENT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The deployment is now absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Vercel conclusively rejected deletion.", True),
        BranchDefinition(DEFECT, "The deployment ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_PROJECTS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PROJECTS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "A page of projects was returned.", False),
        BranchDefinition(PROVIDER_REJECTED, "Vercel rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Vercel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The team ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PROJECT_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PROJECT_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The project was returned.", False),
        BranchDefinition(NOT_FOUND, "The project does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Vercel rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Vercel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The project ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(CREATED, "The project was created.", False),
        BranchDefinition(PROVIDER_REJECTED, "Vercel rejected the create request.", True),
        BranchDefinition(UNCERTAIN, "The project may have been created but could not be confirmed.", True),
        BranchDefinition(DEFECT, "The project name or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The project has the requested name.", False),
        BranchDefinition(NOT_FOUND, "The project does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Vercel rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Vercel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The project ID, name, or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_PROJECT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PROJECT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The project is now absent.", False),
        BranchDefinition(PROVIDER_REJECTED, "Vercel rejected the deletion.", True),
        BranchDefinition(DEFECT, "The project ID or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_PROJECT_DOMAINS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_PROJECT_DOMAINS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "The project domains were returned.", False),
        BranchDefinition(NOT_FOUND, "The project does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Vercel rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Vercel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PROJECT_DOMAIN_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PROJECT_DOMAIN_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The project domain was returned.", False),
        BranchDefinition(NOT_FOUND, "The domain is not assigned to the project.", True),
        BranchDefinition(PROVIDER_REJECTED, "Vercel rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Vercel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

ADD_PROJECT_DOMAIN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ADD_PROJECT_DOMAIN_OPERATION_ID),
    (
        BranchDefinition(ADDED, "The domain was assigned.", False),
        BranchDefinition(PROVIDER_REJECTED, "Vercel rejected the assignment.", True),
        BranchDefinition(UNCERTAIN, "The assignment may have succeeded but could not be confirmed.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_PROJECT_DOMAIN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_PROJECT_DOMAIN_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The domain uses the requested branch.", False),
        BranchDefinition(NOT_FOUND, "The domain is not assigned to the project.", True),
        BranchDefinition(PROVIDER_REJECTED, "Vercel rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Vercel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REMOVE_PROJECT_DOMAIN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REMOVE_PROJECT_DOMAIN_OPERATION_ID),
    (
        BranchDefinition(REMOVED, "The domain is no longer assigned.", False),
        BranchDefinition(PROVIDER_REJECTED, "Vercel rejected the removal.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

VERIFY_PROJECT_DOMAIN_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, VERIFY_PROJECT_DOMAIN_OPERATION_ID),
    (
        BranchDefinition(VERIFIED, "The domain was verified.", False),
        BranchDefinition(NOT_FOUND, "The domain is not assigned to the project.", True),
        BranchDefinition(PROVIDER_REJECTED, "The challenge is incomplete or Vercel rejected it.", True),
        BranchDefinition(INVALID_RESPONSE, "Vercel returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "The input or connection is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
