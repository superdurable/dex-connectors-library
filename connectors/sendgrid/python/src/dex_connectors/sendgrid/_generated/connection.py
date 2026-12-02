# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_LIST_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_LIST_DEFINITION, GET_CONTACT_DEFINITION, GET_LIST_DEFINITION, GET_STATS_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_LISTS_DEFINITION, LIST_TEMPLATES_DEFINITION, SEARCH_CONTACTS_DEFINITION, SEND_MAIL_DEFINITION, UPDATE_LIST_DEFINITION, UPSERT_CONTACT_DEFINITION
from ..models import Contact, ContactIDInput, ContactJobOutput, CreateListInput, DeletedListOutput, GetStatsInput, ListContactsInput, ListIDInput, ListListsInput, ListListsOutput, ListTemplatesInput, MarketingList, SearchContactsInput, SearchContactsOutput, SendMailInput, SendMailOutput, StatsOutput, TemplatesOutput, UpdateListInput, UpsertContactInput

class Connection:

    __slots__ = ('_get_stats', '_list_templates', '_get_contact', '_search_contacts', '_list_contacts', '_upsert_contact', '_delete_contact', '_get_list', '_list_lists', '_update_list', '_delete_list', '_create_list', '_send_mail', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_stats: Query[GetStatsInput, StatsOutput],
        list_templates: Query[ListTemplatesInput, TemplatesOutput],
        get_contact: Query[ContactIDInput, Contact],
        search_contacts: Query[SearchContactsInput, SearchContactsOutput],
        list_contacts: Query[ListContactsInput, SearchContactsOutput],
        upsert_contact: Mutation[UpsertContactInput, ContactJobOutput],
        delete_contact: Mutation[ContactIDInput, ContactJobOutput],
        get_list: Query[ListIDInput, MarketingList],
        list_lists: Query[ListListsInput, ListListsOutput],
        update_list: Mutation[UpdateListInput, MarketingList],
        delete_list: Mutation[ListIDInput, DeletedListOutput],
        create_list: Mutation[CreateListInput, MarketingList],
        send_mail: Mutation[SendMailInput, SendMailOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_stats is None or list_templates is None or get_contact is None or search_contacts is None or list_contacts is None or upsert_contact is None or delete_contact is None or get_list is None or list_lists is None or update_list is None or delete_list is None or create_list is None or send_mail is None:
            raise ValueError("SendGrid connection provider and operations are required")
        if get_stats.definition().operation != GET_STATS_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if list_templates.definition().operation != LIST_TEMPLATES_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if search_contacts.definition().operation != SEARCH_CONTACTS_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if upsert_contact.definition().operation != UPSERT_CONTACT_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if delete_contact.definition().operation != DELETE_CONTACT_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if get_list.definition().operation != GET_LIST_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if list_lists.definition().operation != LIST_LISTS_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if update_list.definition().operation != UPDATE_LIST_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if delete_list.definition().operation != DELETE_LIST_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if create_list.definition().operation != CREATE_LIST_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        if send_mail.definition().operation != SEND_MAIL_DEFINITION.operation:
            raise ValueError("SendGrid connection operation identity differs")
        self.reference = reference
        self._get_stats = get_stats
        self._list_templates = list_templates
        self._get_contact = get_contact
        self._search_contacts = search_contacts
        self._list_contacts = list_contacts
        self._upsert_contact = upsert_contact
        self._delete_contact = delete_contact
        self._get_list = get_list
        self._list_lists = list_lists
        self._update_list = update_list
        self._delete_list = delete_list
        self._create_list = create_list
        self._send_mail = send_mail
        self._client = client

    def get_stats(self) -> Query[GetStatsInput, StatsOutput]:
        return self._get_stats

    def list_templates(self) -> Query[ListTemplatesInput, TemplatesOutput]:
        return self._list_templates

    def get_contact(self) -> Query[ContactIDInput, Contact]:
        return self._get_contact

    def search_contacts(self) -> Query[SearchContactsInput, SearchContactsOutput]:
        return self._search_contacts

    def list_contacts(self) -> Query[ListContactsInput, SearchContactsOutput]:
        return self._list_contacts

    def upsert_contact(self) -> Mutation[UpsertContactInput, ContactJobOutput]:
        return self._upsert_contact

    def delete_contact(self) -> Mutation[ContactIDInput, ContactJobOutput]:
        return self._delete_contact

    def get_list(self) -> Query[ListIDInput, MarketingList]:
        return self._get_list

    def list_lists(self) -> Query[ListListsInput, ListListsOutput]:
        return self._list_lists

    def update_list(self) -> Mutation[UpdateListInput, MarketingList]:
        return self._update_list

    def delete_list(self) -> Mutation[ListIDInput, DeletedListOutput]:
        return self._delete_list

    def create_list(self) -> Mutation[CreateListInput, MarketingList]:
        return self._create_list

    def send_mail(self) -> Mutation[SendMailInput, SendMailOutput]:
        return self._send_mail

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "sendgrid.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("SendGrid connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.sendgrid.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("SendGrid client is required")
    return Connection(reference, client.get_stats(), client.list_templates(), client.get_contact(), client.search_contacts(), client.list_contacts(), client.upsert_contact(), client.delete_contact(), client.get_list(), client.list_lists(), client.update_list(), client.delete_list(), client.create_list(), client.send_mail(), client)

setattr(new_connection, '__module__', 'dex_connectors.sendgrid.connection')


def new_connection_with_operations(
    get_stats: Query[GetStatsInput, StatsOutput],
    list_templates: Query[ListTemplatesInput, TemplatesOutput],
    get_contact: Query[ContactIDInput, Contact],
    search_contacts: Query[SearchContactsInput, SearchContactsOutput],
    list_contacts: Query[ListContactsInput, SearchContactsOutput],
    upsert_contact: Mutation[UpsertContactInput, ContactJobOutput],
    delete_contact: Mutation[ContactIDInput, ContactJobOutput],
    get_list: Query[ListIDInput, MarketingList],
    list_lists: Query[ListListsInput, ListListsOutput],
    update_list: Mutation[UpdateListInput, MarketingList],
    delete_list: Mutation[ListIDInput, DeletedListOutput],
    create_list: Mutation[CreateListInput, MarketingList],
    send_mail: Mutation[SendMailInput, SendMailOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_stats, list_templates, get_contact, search_contacts, list_contacts, upsert_contact, delete_contact, get_list, list_lists, update_list, delete_list, create_list, send_mail)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.sendgrid.connection')


class CredentialMaterialError(ValueError):
    "Stored SendGrid credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("SendGrid stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("SendGrid stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("SendGrid credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("SendGrid credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("SendGrid connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("SendGrid project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("SendGrid project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.sendgrid.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("SendGrid configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("SendGrid configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("SendGrid configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("SendGrid configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
