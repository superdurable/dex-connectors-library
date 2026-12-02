# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable ZendeskSupport management Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.zendesk_support import (
    Connection,
    CountOrganizationsInput,
    CountOrganizationsOutput,
    CreateOrganizationInput,
    CreateOrganizationOutput,
    CreateUserInput,
    CreateUserOutput,
    DeleteOrganizationInput,
    DeleteOrganizationOutput,
    DeleteTicketInput,
    DeleteTicketOutput,
    DeleteUserInput,
    DeleteUserOutput,
    GetOrganizationInput,
    GetOrganizationOutput,
    GetOrganizationRelatedInput,
    GetOrganizationRelatedOutput,
    GetTicketFieldInput,
    GetTicketFieldOutput,
    GetUserInput,
    GetUserOutput,
    GetUserRelatedInput,
    GetUserRelatedOutput,
    ListOrganizationsInput,
    ListOrganizationsOutput,
    ListTicketFieldsInput,
    ListTicketFieldsOutput,
    ListTicketsInput,
    ListTicketsOutput,
    ListUserOrganizationsInput,
    ListUserOrganizationsOutput,
    ListUsersInput,
    ListUsersOutput,
    RecoverSuspendedTicketInput,
    RecoverSuspendedTicketOutput,
    SearchUsersInput,
    SearchUsersOutput,
    UpdateOrganizationInput,
    UpdateOrganizationOutput,
    UpdateUserInput,
    UpdateUserOutput,
    new_count_organizations_step,
    new_create_organization_step,
    new_create_user_step,
    new_delete_organization_step,
    new_delete_ticket_step,
    new_delete_user_step,
    new_get_organization_related_step,
    new_get_organization_step,
    new_get_ticket_field_step,
    new_get_user_related_step,
    new_get_user_step,
    new_list_organizations_step,
    new_list_ticket_fields_step,
    new_list_tickets_step,
    new_list_user_organizations_step,
    new_list_users_step,
    new_recover_suspended_ticket_step,
    new_search_users_step,
    new_update_organization_step,
    new_update_user_step,
)

CONNECTION_NAME = "zendesk-support-desk"


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the listed result."
class _ListTicketsCompleted(dex.Step[QueryResult[ListTicketsOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportListTicketsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListTicketsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTicketsFlow(dex.Flow[ListTicketsInput]):
    """List one bounded cursor page of tickets available to the agent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTicketsCompleted()
        self._operation = new_list_tickets_step(
            step_type="ZendeskSupportListTickets",
            step_input_type=ListTicketsInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "List one bounded cursor page of tickets available to the agent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportListTicketsPython"

    def get_steps(self) -> dex.StepList[ListTicketsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the deleted result."
class _DeleteTicketCompleted(dex.Step[MutationResult[DeleteTicketOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportDeleteTicketCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteTicketOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteTicketFlow(dex.Flow[DeleteTicketInput]):
    """Soft-delete one ticket by ID when the connection has delete permission."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteTicketCompleted()
        self._operation = new_delete_ticket_step(
            step_type="ZendeskSupportDeleteTicket",
            step_input_type=DeleteTicketInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Soft-delete one ticket by ID when the connection has delete permission.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportDeleteTicketPython"

    def get_steps(self) -> dex.StepList[DeleteTicketInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the recovered result."
class _RecoverSuspendedTicketCompleted(dex.Step[MutationResult[RecoverSuspendedTicketOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportRecoverSuspendedTicketCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[RecoverSuspendedTicketOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RecoverSuspendedTicketFlow(dex.Flow[RecoverSuspendedTicketInput]):
    """Recover a suspended ticket for the authenticated agent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RecoverSuspendedTicketCompleted()
        self._operation = new_recover_suspended_ticket_step(
            step_type="ZendeskSupportRecoverSuspendedTicket",
            step_input_type=RecoverSuspendedTicketInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Recover a suspended ticket for the authenticated agent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            recovered=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportRecoverSuspendedTicketPython"

    def get_steps(self) -> dex.StepList[RecoverSuspendedTicketInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the listed result."
class _ListTicketFieldsCompleted(dex.Step[QueryResult[ListTicketFieldsOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportListTicketFieldsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListTicketFieldsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTicketFieldsFlow(dex.Flow[ListTicketFieldsInput]):
    """List one page of system and custom ticket fields."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTicketFieldsCompleted()
        self._operation = new_list_ticket_fields_step(
            step_type="ZendeskSupportListTicketFields",
            step_input_type=ListTicketFieldsInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "List one page of system and custom ticket fields.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportListTicketFieldsPython"

    def get_steps(self) -> dex.StepList[ListTicketFieldsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the found result."
class _GetTicketFieldCompleted(dex.Step[QueryResult[GetTicketFieldOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportGetTicketFieldCompleted"

    def execute(self, context: dex.Context, input: QueryResult[GetTicketFieldOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTicketFieldFlow(dex.Flow[GetTicketFieldInput]):
    """Read one ticket field by its numeric Zendesk ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetTicketFieldCompleted()
        self._operation = new_get_ticket_field_step(
            step_type="ZendeskSupportGetTicketField",
            step_input_type=GetTicketFieldInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Read one ticket field by its numeric Zendesk ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportGetTicketFieldPython"

    def get_steps(self) -> dex.StepList[GetTicketFieldInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the listed result."
class _ListUsersCompleted(dex.Step[QueryResult[ListUsersOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportListUsersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListUsersOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListUsersFlow(dex.Flow[ListUsersInput]):
    """List one cursor page of users visible to the authenticated agent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListUsersCompleted()
        self._operation = new_list_users_step(
            step_type="ZendeskSupportListUsers",
            step_input_type=ListUsersInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "List one cursor page of users visible to the authenticated agent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportListUsersPython"

    def get_steps(self) -> dex.StepList[ListUsersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the found result."
class _GetUserCompleted(dex.Step[QueryResult[GetUserOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportGetUserCompleted"

    def execute(self, context: dex.Context, input: QueryResult[GetUserOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetUserFlow(dex.Flow[GetUserInput]):
    """Read one user by numeric Zendesk ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetUserCompleted()
        self._operation = new_get_user_step(
            step_type="ZendeskSupportGetUser",
            step_input_type=GetUserInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Read one user by numeric Zendesk ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportGetUserPython"

    def get_steps(self) -> dex.StepList[GetUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the searched result."
class _SearchUsersCompleted(dex.Step[QueryResult[SearchUsersOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportSearchUsersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SearchUsersOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchUsersFlow(dex.Flow[SearchUsersInput]):
    """Search users by a nonempty Zendesk query using offset pagination."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchUsersCompleted()
        self._operation = new_search_users_step(
            step_type="ZendeskSupportSearchUsers",
            step_input_type=SearchUsersInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Search users by a nonempty Zendesk query using offset pagination.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            searched=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportSearchUsersPython"

    def get_steps(self) -> dex.StepList[SearchUsersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the created result."
class _CreateUserCompleted(dex.Step[MutationResult[CreateUserOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportCreateUserCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreateUserOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateUserFlow(dex.Flow[CreateUserInput]):
    """Create a user and use a derived external ID for read-back when blank."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateUserCompleted()
        self._operation = new_create_user_step(
            step_type="ZendeskSupportCreateUser",
            step_input_type=CreateUserInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Create a user and use a derived external ID for read-back when blank.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportCreateUserPython"

    def get_steps(self) -> dex.StepList[CreateUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the updated result."
class _UpdateUserCompleted(dex.Step[MutationResult[UpdateUserOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportUpdateUserCompleted"

    def execute(self, context: dex.Context, input: MutationResult[UpdateUserOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateUserFlow(dex.Flow[UpdateUserInput]):
    """Replace selected end-user profile fields by user ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateUserCompleted()
        self._operation = new_update_user_step(
            step_type="ZendeskSupportUpdateUser",
            step_input_type=UpdateUserInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Replace selected end-user profile fields by user ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportUpdateUserPython"

    def get_steps(self) -> dex.StepList[UpdateUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the deleted result."
class _DeleteUserCompleted(dex.Step[MutationResult[DeleteUserOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportDeleteUserCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteUserOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteUserFlow(dex.Flow[DeleteUserInput]):
    """Delete one user by ID; Zendesk does not allow recovery."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteUserCompleted()
        self._operation = new_delete_user_step(
            step_type="ZendeskSupportDeleteUser",
            step_input_type=DeleteUserInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Delete one user by ID; Zendesk does not allow recovery.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportDeleteUserPython"

    def get_steps(self) -> dex.StepList[DeleteUserInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the listed result."
class _ListOrganizationsCompleted(dex.Step[QueryResult[ListOrganizationsOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportListOrganizationsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ListOrganizationsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListOrganizationsFlow(dex.Flow[ListOrganizationsInput]):
    """List one cursor page of organizations visible to the connection's agent."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListOrganizationsCompleted()
        self._operation = new_list_organizations_step(
            step_type="ZendeskSupportListOrganizations",
            step_input_type=ListOrganizationsInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "List one cursor page of organizations visible to the connection's agent.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportListOrganizationsPython"

    def get_steps(self) -> dex.StepList[ListOrganizationsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the counted result."
class _CountOrganizationsCompleted(dex.Step[QueryResult[CountOrganizationsOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportCountOrganizationsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CountOrganizationsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CountOrganizationsFlow(dex.Flow[CountOrganizationsInput]):
    """Read Zendesk's approximate organization count."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CountOrganizationsCompleted()
        self._operation = new_count_organizations_step(
            step_type="ZendeskSupportCountOrganizations",
            step_input_type=CountOrganizationsInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Read Zendesk's approximate organization count.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            counted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportCountOrganizationsPython"

    def get_steps(self) -> dex.StepList[CountOrganizationsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the found result."
class _GetOrganizationCompleted(dex.Step[QueryResult[GetOrganizationOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportGetOrganizationCompleted"

    def execute(self, context: dex.Context, input: QueryResult[GetOrganizationOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOrganizationFlow(dex.Flow[GetOrganizationInput]):
    """Read one organization by its numeric Zendesk ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOrganizationCompleted()
        self._operation = new_get_organization_step(
            step_type="ZendeskSupportGetOrganization",
            step_input_type=GetOrganizationInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Read one organization by its numeric Zendesk ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportGetOrganizationPython"

    def get_steps(self) -> dex.StepList[GetOrganizationInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the found result."
class _GetOrganizationRelatedCompleted(dex.Step[QueryResult[GetOrganizationRelatedOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportGetOrganizationRelatedCompleted"

    def execute(
        self, context: dex.Context, input: QueryResult[GetOrganizationRelatedOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOrganizationRelatedFlow(dex.Flow[GetOrganizationRelatedInput]):
    """Read ticket and user counts related to one organization."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOrganizationRelatedCompleted()
        self._operation = new_get_organization_related_step(
            step_type="ZendeskSupportGetOrganizationRelated",
            step_input_type=GetOrganizationRelatedInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Read ticket and user counts related to one organization.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportGetOrganizationRelatedPython"

    def get_steps(self) -> dex.StepList[GetOrganizationRelatedInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the listed result."
class _ListUserOrganizationsCompleted(dex.Step[QueryResult[ListUserOrganizationsOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportListUserOrganizationsCompleted"

    def execute(
        self, context: dex.Context, input: QueryResult[ListUserOrganizationsOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListUserOrganizationsFlow(dex.Flow[ListUserOrganizationsInput]):
    """List one cursor page of organizations associated with a user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListUserOrganizationsCompleted()
        self._operation = new_list_user_organizations_step(
            step_type="ZendeskSupportListUserOrganizations",
            step_input_type=ListUserOrganizationsInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "List one cursor page of organizations associated with a user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportListUserOrganizationsPython"

    def get_steps(self) -> dex.StepList[ListUserOrganizationsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the found result."
class _GetUserRelatedCompleted(dex.Step[QueryResult[GetUserRelatedOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportGetUserRelatedCompleted"

    def execute(self, context: dex.Context, input: QueryResult[GetUserRelatedOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetUserRelatedFlow(dex.Flow[GetUserRelatedInput]):
    """Read ticket and subscription counts related to one user."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetUserRelatedCompleted()
        self._operation = new_get_user_related_step(
            step_type="ZendeskSupportGetUserRelated",
            step_input_type=GetUserRelatedInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Read ticket and subscription counts related to one user.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportGetUserRelatedPython"

    def get_steps(self) -> dex.StepList[GetUserRelatedInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the created result."
class _CreateOrganizationCompleted(dex.Step[MutationResult[CreateOrganizationOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportCreateOrganizationCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[CreateOrganizationOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOrganizationFlow(dex.Flow[CreateOrganizationInput]):
    """Create an organization and derive an external ID when blank."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOrganizationCompleted()
        self._operation = new_create_organization_step(
            step_type="ZendeskSupportCreateOrganization",
            step_input_type=CreateOrganizationInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Create an organization and derive an external ID when blank.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportCreateOrganizationPython"

    def get_steps(self) -> dex.StepList[CreateOrganizationInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the updated result."
class _UpdateOrganizationCompleted(dex.Step[MutationResult[UpdateOrganizationOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportUpdateOrganizationCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[UpdateOrganizationOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateOrganizationFlow(dex.Flow[UpdateOrganizationInput]):
    """Replace selected organization fields by numeric ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateOrganizationCompleted()
        self._operation = new_update_organization_step(
            step_type="ZendeskSupportUpdateOrganization",
            step_input_type=UpdateOrganizationInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Replace selected organization fields by numeric ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportUpdateOrganizationPython"

    def get_steps(self) -> dex.StepList[UpdateOrganizationInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-support group-label:"Zendesk Support"
# dex:explanation text:"Return the deleted result."
class _DeleteOrganizationCompleted(dex.Step[MutationResult[DeleteOrganizationOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSupportDeleteOrganizationCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[DeleteOrganizationOutput]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteOrganizationFlow(dex.Flow[DeleteOrganizationInput]):
    """Delete one organization by numeric ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteOrganizationCompleted()
        self._operation = new_delete_organization_step(
            step_type="ZendeskSupportDeleteOrganization",
            step_input_type=DeleteOrganizationInput,
            annotations={
                "groupId": "zendesk-support",
                "groupLabel": "Zendesk Support",
                "explanation": "Delete one organization by numeric ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSupportDeleteOrganizationPython"

    def get_steps(self) -> dex.StepList[DeleteOrganizationInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
