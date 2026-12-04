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
    TriggerDefinition,
    TriggerRef,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "zendesk-support"
PROVIDER = "zendesk"
LIST_TICKETS_OPERATION_ID = "listTickets"
DELETE_TICKET_OPERATION_ID = "deleteTicket"
RECOVER_SUSPENDED_TICKET_OPERATION_ID = "recoverSuspendedTicket"
LIST_TICKET_FIELDS_OPERATION_ID = "listTicketFields"
GET_TICKET_FIELD_OPERATION_ID = "getTicketField"
LIST_USERS_OPERATION_ID = "listUsers"
GET_USER_OPERATION_ID = "getUser"
SEARCH_USERS_OPERATION_ID = "searchUsers"
CREATE_USER_OPERATION_ID = "createUser"
UPDATE_USER_OPERATION_ID = "updateUser"
DELETE_USER_OPERATION_ID = "deleteUser"
LIST_ORGANIZATIONS_OPERATION_ID = "listOrganizations"
COUNT_ORGANIZATIONS_OPERATION_ID = "countOrganizations"
GET_ORGANIZATION_OPERATION_ID = "getOrganization"
GET_ORGANIZATION_RELATED_OPERATION_ID = "getOrganizationRelated"
LIST_USER_ORGANIZATIONS_OPERATION_ID = "listUserOrganizations"
GET_USER_RELATED_OPERATION_ID = "getUserRelated"
CREATE_ORGANIZATION_OPERATION_ID = "createOrganization"
UPDATE_ORGANIZATION_OPERATION_ID = "updateOrganization"
DELETE_ORGANIZATION_OPERATION_ID = "deleteOrganization"
SEARCH_TICKETS_OPERATION_ID = "searchTickets"
GET_TICKET_OPERATION_ID = "getTicket"
CREATE_TICKET_OPERATION_ID = "createTicket"
UPDATE_TICKET_OPERATION_ID = "updateTicket"
CONFLICT = "conflict"
COUNTED = "counted"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
RECOVERED = "recovered"
SEARCHED = "searched"
UNCERTAIN = "uncertain"
UPDATED = "updated"

LIST_TICKETS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TICKETS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Zendesk returned one ticket page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the list.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Page input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

DELETE_TICKET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_TICKET_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Zendesk accepted the ticket deletion.", False),
        BranchDefinition(NOT_FOUND, "The ticket does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the delete.", True),
        BranchDefinition(DEFECT, "Ticket ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

RECOVER_SUSPENDED_TICKET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, RECOVER_SUSPENDED_TICKET_OPERATION_ID),
    (
        BranchDefinition(RECOVERED, "Zendesk recovered the suspended ticket.", False),
        BranchDefinition(NOT_FOUND, "The suspended ticket does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the recovery.", True),
        BranchDefinition(DEFECT, "Suspended ticket ID or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The recovery may have succeeded but could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

LIST_TICKET_FIELDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_TICKET_FIELDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Zendesk returned one ticket-field page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Page input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TICKET_FIELD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TICKET_FIELD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Zendesk returned the ticket field.", False),
        BranchDefinition(NOT_FOUND, "The ticket field does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Field ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_USERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_USERS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Zendesk returned one user page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the list.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Page input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_USER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Zendesk returned the user.", False),
        BranchDefinition(NOT_FOUND, "The user does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "User ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_USERS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_USERS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Zendesk returned one matching user page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the search.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Search input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_USER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Zendesk created or confirmed this end user.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk conclusively rejected the create.", True),
        BranchDefinition(DEFECT, "User input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The create may have succeeded but could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_USER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Zendesk returned the updated user.", False),
        BranchDefinition(NOT_FOUND, "The user does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the update.", True),
        BranchDefinition(DEFECT, "User input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_USER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_USER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Zendesk accepted the user deletion.", False),
        BranchDefinition(NOT_FOUND, "The user does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the deletion.", True),
        BranchDefinition(DEFECT, "User ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_ORGANIZATIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ORGANIZATIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Zendesk returned one organization page.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the list.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Page input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

COUNT_ORGANIZATIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, COUNT_ORGANIZATIONS_OPERATION_ID),
    (
        BranchDefinition(COUNTED, "Zendesk returned the approximate count.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the count.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Credentials or connector configuration are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ORGANIZATION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ORGANIZATION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Zendesk returned the organization.", False),
        BranchDefinition(NOT_FOUND, "The organization does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Organization ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_ORGANIZATION_RELATED_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_ORGANIZATION_RELATED_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Zendesk returned organization-related counts.", False),
        BranchDefinition(NOT_FOUND, "The organization does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Organization ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

LIST_USER_ORGANIZATIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_USER_ORGANIZATIONS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Zendesk returned one organization page for the user.", False),
        BranchDefinition(NOT_FOUND, "The user does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the list.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "User ID or page input is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_USER_RELATED_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_USER_RELATED_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Zendesk returned user-related counts.", False),
        BranchDefinition(NOT_FOUND, "The user does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "User ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_ORGANIZATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_ORGANIZATION_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Zendesk created or confirmed this organization.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk conclusively rejected the create.", True),
        BranchDefinition(DEFECT, "Organization input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The create may have succeeded but could not be confirmed.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_ORGANIZATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_ORGANIZATION_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Zendesk returned the updated organization.", False),
        BranchDefinition(NOT_FOUND, "The organization does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the update.", True),
        BranchDefinition(DEFECT, "Organization input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_ORGANIZATION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_ORGANIZATION_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Zendesk accepted the organization deletion.", False),
        BranchDefinition(NOT_FOUND, "The organization does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk rejected the deletion.", True),
        BranchDefinition(DEFECT, "Organization ID or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

SEARCH_TICKETS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_TICKETS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "One page of matching tickets was returned; it may be empty.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk conclusively rejected the search, such as invalid credentials, a missing permission, or an expired cursor.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned an invalid or oversized search page.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TICKET_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TICKET_OPERATION_ID),
    (
        BranchDefinition(FOUND, "The ticket and its latest comments were read.", False),
        BranchDefinition(NOT_FOUND, "The ticket does not exist or is not visible to the connection's agent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk conclusively rejected the ticket read.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned an invalid or oversized ticket or comment page.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_TICKET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_TICKET_OPERATION_ID),
    (
        BranchDefinition(CREATED, "The ticket exists; a repeated attempt returns the ticket the first attempt created.", False),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk conclusively rejected the ticket with HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422 and a readable body that carries no ticket and does not echo the API token, such as an invalid requester, group, or assignee, or a reused Idempotency-Key with another body; no ticket was created.", True),
        BranchDefinition(INVALID_RESPONSE, "Kept for compatibility and never selected: an invalid or oversized answer is an unknown outcome that repeats the identical keyed request.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

UPDATE_TICKET_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_TICKET_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The ticket holds the requested change; a repeated attempt finds its own earlier change instead of adding a second comment.", False),
        BranchDefinition(NOT_FOUND, "The ticket does not exist or is not visible to the connection's agent, and no earlier attempt of this Step may have written it.", True),
        BranchDefinition(CONFLICT, "The ticket read before the first write changed after expectedUpdatedAt, so nothing was written.", True),
        BranchDefinition(PROVIDER_REJECTED, "Zendesk conclusively rejected the reads or the first write with HTTP 400, 401, 403, 411, 413, 414, 415, or 422 and a readable body that carries no ticket and, for the write, does not echo the API token, such as updating a closed ticket or assigning an unknown agent; nothing was written.", True),
        BranchDefinition(INVALID_RESPONSE, "Zendesk returned an invalid or oversized ticket or audit page on the read before the first write, so nothing was written.", True),
        BranchDefinition(UNCERTAIN, "The ticket and its latest audit page show no change by this Step, yet the change and its comment may still appear: the send cap is reached, Zendesk refused or contradicted the request after an earlier send whose outcome could not be confirmed, Zendesk accepted a write that the read-back cannot confirm, or the credentials became unusable after a possible send. Below the cap, an unconfirmed write that Zendesk did not accept is read back and then resent.", True),
        BranchDefinition(DEFECT, "Local input, connection configuration, or connector definition is invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=RetryPolicy(timedelta(seconds=1), 2, timedelta(seconds=60), 6, timedelta(seconds=300)),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

TICKET_CHANGED_TRIGGER_DEFINITION = TriggerDefinition(
    trigger=TriggerRef(connector_id=CONNECTOR_ID, trigger_name="ticketChanged"),
    description="Receive each ticket created, updated, or deleted in the account, read through Zendesk's cursor-based incremental ticket export; the first run records a baseline and delivers no existing tickets. Requires an admin connection.",
)
