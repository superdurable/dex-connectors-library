# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, PROVIDER, COUNT_ORGANIZATIONS_DEFINITION, CREATE_ORGANIZATION_DEFINITION, CREATE_TICKET_DEFINITION, CREATE_USER_DEFINITION, DELETE_ORGANIZATION_DEFINITION, DELETE_TICKET_DEFINITION, DELETE_USER_DEFINITION, GET_ORGANIZATION_DEFINITION, GET_ORGANIZATION_RELATED_DEFINITION, GET_TICKET_DEFINITION, GET_TICKET_FIELD_DEFINITION, GET_USER_DEFINITION, GET_USER_RELATED_DEFINITION, LIST_ORGANIZATIONS_DEFINITION, LIST_TICKETS_DEFINITION, LIST_TICKET_FIELDS_DEFINITION, LIST_USERS_DEFINITION, LIST_USER_ORGANIZATIONS_DEFINITION, RECOVER_SUSPENDED_TICKET_DEFINITION, SEARCH_TICKETS_DEFINITION, SEARCH_USERS_DEFINITION, UPDATE_ORGANIZATION_DEFINITION, UPDATE_TICKET_DEFINITION, UPDATE_USER_DEFINITION
from ..models import CountOrganizationsInput, CountOrganizationsOutput, CreateOrganizationInput, CreateOrganizationOutput, CreateTicketInput, CreateTicketOutput, CreateUserInput, CreateUserOutput, DeleteOrganizationInput, DeleteOrganizationOutput, DeleteTicketInput, DeleteTicketOutput, DeleteUserInput, DeleteUserOutput, GetOrganizationInput, GetOrganizationOutput, GetOrganizationRelatedInput, GetOrganizationRelatedOutput, GetTicketFieldInput, GetTicketFieldOutput, GetTicketInput, GetUserInput, GetUserOutput, GetUserRelatedInput, GetUserRelatedOutput, ListOrganizationsInput, ListOrganizationsOutput, ListTicketFieldsInput, ListTicketFieldsOutput, ListTicketsInput, ListTicketsOutput, ListUserOrganizationsInput, ListUserOrganizationsOutput, ListUsersInput, ListUsersOutput, RecoverSuspendedTicketInput, RecoverSuspendedTicketOutput, SearchTicketsInput, SearchTicketsOutput, SearchUsersInput, SearchUsersOutput, TicketDetails, UpdateOrganizationInput, UpdateOrganizationOutput, UpdateTicketInput, UpdateTicketOutput, UpdateUserInput, UpdateUserOutput

class Connection:

    __slots__ = ('_list_tickets', '_delete_ticket', '_recover_suspended_ticket', '_list_ticket_fields', '_get_ticket_field', '_list_users', '_get_user', '_search_users', '_create_user', '_update_user', '_delete_user', '_list_organizations', '_count_organizations', '_get_organization', '_get_organization_related', '_list_user_organizations', '_get_user_related', '_create_organization', '_update_organization', '_delete_organization', '_search_tickets', '_get_ticket', '_create_ticket', '_update_ticket', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_tickets: Query[ListTicketsInput, ListTicketsOutput],
        delete_ticket: Mutation[DeleteTicketInput, DeleteTicketOutput],
        recover_suspended_ticket: Mutation[RecoverSuspendedTicketInput, RecoverSuspendedTicketOutput],
        list_ticket_fields: Query[ListTicketFieldsInput, ListTicketFieldsOutput],
        get_ticket_field: Query[GetTicketFieldInput, GetTicketFieldOutput],
        list_users: Query[ListUsersInput, ListUsersOutput],
        get_user: Query[GetUserInput, GetUserOutput],
        search_users: Query[SearchUsersInput, SearchUsersOutput],
        create_user: Mutation[CreateUserInput, CreateUserOutput],
        update_user: Mutation[UpdateUserInput, UpdateUserOutput],
        delete_user: Mutation[DeleteUserInput, DeleteUserOutput],
        list_organizations: Query[ListOrganizationsInput, ListOrganizationsOutput],
        count_organizations: Query[CountOrganizationsInput, CountOrganizationsOutput],
        get_organization: Query[GetOrganizationInput, GetOrganizationOutput],
        get_organization_related: Query[GetOrganizationRelatedInput, GetOrganizationRelatedOutput],
        list_user_organizations: Query[ListUserOrganizationsInput, ListUserOrganizationsOutput],
        get_user_related: Query[GetUserRelatedInput, GetUserRelatedOutput],
        create_organization: Mutation[CreateOrganizationInput, CreateOrganizationOutput],
        update_organization: Mutation[UpdateOrganizationInput, UpdateOrganizationOutput],
        delete_organization: Mutation[DeleteOrganizationInput, DeleteOrganizationOutput],
        search_tickets: Query[SearchTicketsInput, SearchTicketsOutput],
        get_ticket: Query[GetTicketInput, TicketDetails],
        create_ticket: Mutation[CreateTicketInput, CreateTicketOutput],
        update_ticket: Mutation[UpdateTicketInput, UpdateTicketOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != PROVIDER or list_tickets is None or delete_ticket is None or recover_suspended_ticket is None or list_ticket_fields is None or get_ticket_field is None or list_users is None or get_user is None or search_users is None or create_user is None or update_user is None or delete_user is None or list_organizations is None or count_organizations is None or get_organization is None or get_organization_related is None or list_user_organizations is None or get_user_related is None or create_organization is None or update_organization is None or delete_organization is None or search_tickets is None or get_ticket is None or create_ticket is None or update_ticket is None:
            raise ValueError("Zendesk Support connection provider and operations are required")
        if list_tickets.definition().operation != LIST_TICKETS_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if delete_ticket.definition().operation != DELETE_TICKET_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if recover_suspended_ticket.definition().operation != RECOVER_SUSPENDED_TICKET_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if list_ticket_fields.definition().operation != LIST_TICKET_FIELDS_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if get_ticket_field.definition().operation != GET_TICKET_FIELD_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if list_users.definition().operation != LIST_USERS_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if get_user.definition().operation != GET_USER_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if search_users.definition().operation != SEARCH_USERS_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if create_user.definition().operation != CREATE_USER_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if update_user.definition().operation != UPDATE_USER_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if delete_user.definition().operation != DELETE_USER_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if list_organizations.definition().operation != LIST_ORGANIZATIONS_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if count_organizations.definition().operation != COUNT_ORGANIZATIONS_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if get_organization.definition().operation != GET_ORGANIZATION_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if get_organization_related.definition().operation != GET_ORGANIZATION_RELATED_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if list_user_organizations.definition().operation != LIST_USER_ORGANIZATIONS_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if get_user_related.definition().operation != GET_USER_RELATED_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if create_organization.definition().operation != CREATE_ORGANIZATION_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if update_organization.definition().operation != UPDATE_ORGANIZATION_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if delete_organization.definition().operation != DELETE_ORGANIZATION_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if search_tickets.definition().operation != SEARCH_TICKETS_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if get_ticket.definition().operation != GET_TICKET_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if create_ticket.definition().operation != CREATE_TICKET_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        if update_ticket.definition().operation != UPDATE_TICKET_DEFINITION.operation:
            raise ValueError("Zendesk Support connection operation identity differs")
        self.reference = reference
        self._list_tickets = list_tickets
        self._delete_ticket = delete_ticket
        self._recover_suspended_ticket = recover_suspended_ticket
        self._list_ticket_fields = list_ticket_fields
        self._get_ticket_field = get_ticket_field
        self._list_users = list_users
        self._get_user = get_user
        self._search_users = search_users
        self._create_user = create_user
        self._update_user = update_user
        self._delete_user = delete_user
        self._list_organizations = list_organizations
        self._count_organizations = count_organizations
        self._get_organization = get_organization
        self._get_organization_related = get_organization_related
        self._list_user_organizations = list_user_organizations
        self._get_user_related = get_user_related
        self._create_organization = create_organization
        self._update_organization = update_organization
        self._delete_organization = delete_organization
        self._search_tickets = search_tickets
        self._get_ticket = get_ticket
        self._create_ticket = create_ticket
        self._update_ticket = update_ticket
        self._client = client

    def list_tickets(self) -> Query[ListTicketsInput, ListTicketsOutput]:
        return self._list_tickets

    def delete_ticket(self) -> Mutation[DeleteTicketInput, DeleteTicketOutput]:
        return self._delete_ticket

    def recover_suspended_ticket(self) -> Mutation[RecoverSuspendedTicketInput, RecoverSuspendedTicketOutput]:
        return self._recover_suspended_ticket

    def list_ticket_fields(self) -> Query[ListTicketFieldsInput, ListTicketFieldsOutput]:
        return self._list_ticket_fields

    def get_ticket_field(self) -> Query[GetTicketFieldInput, GetTicketFieldOutput]:
        return self._get_ticket_field

    def list_users(self) -> Query[ListUsersInput, ListUsersOutput]:
        return self._list_users

    def get_user(self) -> Query[GetUserInput, GetUserOutput]:
        return self._get_user

    def search_users(self) -> Query[SearchUsersInput, SearchUsersOutput]:
        return self._search_users

    def create_user(self) -> Mutation[CreateUserInput, CreateUserOutput]:
        return self._create_user

    def update_user(self) -> Mutation[UpdateUserInput, UpdateUserOutput]:
        return self._update_user

    def delete_user(self) -> Mutation[DeleteUserInput, DeleteUserOutput]:
        return self._delete_user

    def list_organizations(self) -> Query[ListOrganizationsInput, ListOrganizationsOutput]:
        return self._list_organizations

    def count_organizations(self) -> Query[CountOrganizationsInput, CountOrganizationsOutput]:
        return self._count_organizations

    def get_organization(self) -> Query[GetOrganizationInput, GetOrganizationOutput]:
        return self._get_organization

    def get_organization_related(self) -> Query[GetOrganizationRelatedInput, GetOrganizationRelatedOutput]:
        return self._get_organization_related

    def list_user_organizations(self) -> Query[ListUserOrganizationsInput, ListUserOrganizationsOutput]:
        return self._list_user_organizations

    def get_user_related(self) -> Query[GetUserRelatedInput, GetUserRelatedOutput]:
        return self._get_user_related

    def create_organization(self) -> Mutation[CreateOrganizationInput, CreateOrganizationOutput]:
        return self._create_organization

    def update_organization(self) -> Mutation[UpdateOrganizationInput, UpdateOrganizationOutput]:
        return self._update_organization

    def delete_organization(self) -> Mutation[DeleteOrganizationInput, DeleteOrganizationOutput]:
        return self._delete_organization

    def search_tickets(self) -> Query[SearchTicketsInput, SearchTicketsOutput]:
        return self._search_tickets

    def get_ticket(self) -> Query[GetTicketInput, TicketDetails]:
        return self._get_ticket

    def create_ticket(self) -> Mutation[CreateTicketInput, CreateTicketOutput]:
        return self._create_ticket

    def update_ticket(self) -> Mutation[UpdateTicketInput, UpdateTicketOutput]:
        return self._update_ticket

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "zendesk_support.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Zendesk Support connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.zendesk_support.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Zendesk Support client is required")
    return Connection(reference, client.list_tickets(), client.delete_ticket(), client.recover_suspended_ticket(), client.list_ticket_fields(), client.get_ticket_field(), client.list_users(), client.get_user(), client.search_users(), client.create_user(), client.update_user(), client.delete_user(), client.list_organizations(), client.count_organizations(), client.get_organization(), client.get_organization_related(), client.list_user_organizations(), client.get_user_related(), client.create_organization(), client.update_organization(), client.delete_organization(), client.search_tickets(), client.get_ticket(), client.create_ticket(), client.update_ticket(), client)

setattr(new_connection, '__module__', 'dex_connectors.zendesk_support.connection')


def new_connection_with_operations(
    list_tickets: Query[ListTicketsInput, ListTicketsOutput],
    delete_ticket: Mutation[DeleteTicketInput, DeleteTicketOutput],
    recover_suspended_ticket: Mutation[RecoverSuspendedTicketInput, RecoverSuspendedTicketOutput],
    list_ticket_fields: Query[ListTicketFieldsInput, ListTicketFieldsOutput],
    get_ticket_field: Query[GetTicketFieldInput, GetTicketFieldOutput],
    list_users: Query[ListUsersInput, ListUsersOutput],
    get_user: Query[GetUserInput, GetUserOutput],
    search_users: Query[SearchUsersInput, SearchUsersOutput],
    create_user: Mutation[CreateUserInput, CreateUserOutput],
    update_user: Mutation[UpdateUserInput, UpdateUserOutput],
    delete_user: Mutation[DeleteUserInput, DeleteUserOutput],
    list_organizations: Query[ListOrganizationsInput, ListOrganizationsOutput],
    count_organizations: Query[CountOrganizationsInput, CountOrganizationsOutput],
    get_organization: Query[GetOrganizationInput, GetOrganizationOutput],
    get_organization_related: Query[GetOrganizationRelatedInput, GetOrganizationRelatedOutput],
    list_user_organizations: Query[ListUserOrganizationsInput, ListUserOrganizationsOutput],
    get_user_related: Query[GetUserRelatedInput, GetUserRelatedOutput],
    create_organization: Mutation[CreateOrganizationInput, CreateOrganizationOutput],
    update_organization: Mutation[UpdateOrganizationInput, UpdateOrganizationOutput],
    delete_organization: Mutation[DeleteOrganizationInput, DeleteOrganizationOutput],
    search_tickets: Query[SearchTicketsInput, SearchTicketsOutput],
    get_ticket: Query[GetTicketInput, TicketDetails],
    create_ticket: Mutation[CreateTicketInput, CreateTicketOutput],
    update_ticket: Mutation[UpdateTicketInput, UpdateTicketOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_tickets, delete_ticket, recover_suspended_ticket, list_ticket_fields, get_ticket_field, list_users, get_user, search_users, create_user, update_user, delete_user, list_organizations, count_organizations, get_organization, get_organization_related, list_user_organizations, get_user_related, create_organization, update_organization, delete_organization, search_tickets, get_ticket, create_ticket, update_ticket)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.zendesk_support.connection')


class CredentialMaterialError(ValueError):
    "Stored Zendesk Support credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Zendesk Support stored credential does not match the connector credential fields")
        if set(material) - set(('email', 'api_token')):
            raise CredentialMaterialError("Zendesk Support stored credential does not match the connector credential fields")
        email = material.get("email")
        if email is not None and not (isinstance(email, str)):
            raise CredentialMaterialError("Zendesk Support credential email has an invalid type")
        api_token = material.get("api_token")
        if api_token is not None and not (isinstance(api_token, str)):
            raise CredentialMaterialError("Zendesk Support credential api_token has an invalid type")
        if not email:
            raise CredentialMaterialError("Zendesk Support credential email is required")
        if not api_token:
            raise CredentialMaterialError("Zendesk Support credential api_token is required")
        return Credentials(email, SecretString(api_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Zendesk Support connection requires loaded project configuration")
    reference = ConnectionRef(PROVIDER, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Zendesk Support project connection is missing or duplicated")
    if matching[0].provider != PROVIDER:
        raise ValueError("Zendesk Support project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.zendesk_support.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"subdomain", "maxResponseBytes", "pollInterval"}:
        raise ValueError("Zendesk Support configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "subdomain" in value:
        subdomain = value["subdomain"]
        if not (isinstance(subdomain, str)):
            raise ValueError("Zendesk Support configuration subdomain has an invalid type")
        config_arguments['subdomain'] = subdomain
    else:
        raise ValueError("Zendesk Support configuration subdomain is required")
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Zendesk Support configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    if "pollInterval" in value:
        poll_interval = value["pollInterval"]
        if not (type(poll_interval) is int):
            raise ValueError("Zendesk Support configuration pollInterval has an invalid type")
        config_arguments['poll_interval_seconds'] = poll_interval / 1_000_000_000
    return Config(**config_arguments)
