# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_CONTACT_DEFINITION, DELETE_CONTACT_DEFINITION, GET_CONTACT_DEFINITION, LIST_CONTACTS_DEFINITION, UPDATE_CONTACT_DEFINITION
from ..models import ContactMetadata, ContactsPage, CreateContactInput, CreateContactOutput, DeleteContactInput, DeleteContactOutput, GetContactInput, ListContactsInput, UpdateContactInput

class Connection:

    __slots__ = ('_list_contacts', '_get_contact', '_create_contact', '_update_contact', '_delete_contact', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_contacts: Query[ListContactsInput, ContactsPage],
        get_contact: Query[GetContactInput, ContactMetadata],
        create_contact: Mutation[CreateContactInput, CreateContactOutput],
        update_contact: Mutation[UpdateContactInput, ContactMetadata],
        delete_contact: Mutation[DeleteContactInput, DeleteContactOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_contacts is None or get_contact is None or create_contact is None or update_contact is None or delete_contact is None:
            raise ValueError("GetResponse connection provider and operations are required")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("GetResponse connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("GetResponse connection operation identity differs")
        if create_contact.definition().operation != CREATE_CONTACT_DEFINITION.operation:
            raise ValueError("GetResponse connection operation identity differs")
        if update_contact.definition().operation != UPDATE_CONTACT_DEFINITION.operation:
            raise ValueError("GetResponse connection operation identity differs")
        if delete_contact.definition().operation != DELETE_CONTACT_DEFINITION.operation:
            raise ValueError("GetResponse connection operation identity differs")
        self.reference = reference
        self._list_contacts = list_contacts
        self._get_contact = get_contact
        self._create_contact = create_contact
        self._update_contact = update_contact
        self._delete_contact = delete_contact
        self._client = client

    def list_contacts(self) -> Query[ListContactsInput, ContactsPage]:
        return self._list_contacts

    def get_contact(self) -> Query[GetContactInput, ContactMetadata]:
        return self._get_contact

    def create_contact(self) -> Mutation[CreateContactInput, CreateContactOutput]:
        return self._create_contact

    def update_contact(self) -> Mutation[UpdateContactInput, ContactMetadata]:
        return self._update_contact

    def delete_contact(self) -> Mutation[DeleteContactInput, DeleteContactOutput]:
        return self._delete_contact

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "getresponse.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("GetResponse connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.getresponse.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("GetResponse client is required")
    return Connection(reference, client.list_contacts(), client.get_contact(), client.create_contact(), client.update_contact(), client.delete_contact(), client)

setattr(new_connection, '__module__', 'dex_connectors.getresponse.connection')


def new_connection_with_operations(
    list_contacts: Query[ListContactsInput, ContactsPage],
    get_contact: Query[GetContactInput, ContactMetadata],
    create_contact: Mutation[CreateContactInput, CreateContactOutput],
    update_contact: Mutation[UpdateContactInput, ContactMetadata],
    delete_contact: Mutation[DeleteContactInput, DeleteContactOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_contacts, get_contact, create_contact, update_contact, delete_contact)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.getresponse.connection')


class CredentialMaterialError(ValueError):
    "Stored GetResponse credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("GetResponse stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("GetResponse stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("GetResponse credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("GetResponse credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("GetResponse connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("GetResponse project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("GetResponse project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.getresponse.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("GetResponse configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("GetResponse configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("GetResponse configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("GetResponse configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
