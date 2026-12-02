# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_CONTACT_DEFINITION, CREATE_CONTACT_NOTE_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_CONTACT_NOTE_DEFINITION, GET_CONTACT_DEFINITION, GET_CONTACT_NOTE_DEFINITION, LIST_CONTACT_IDS_DEFINITION, LIST_CONTACT_NOTES_DEFINITION, SEARCH_CONTACT_IDS_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_CONTACT_NOTE_DEFINITION
from ..models import ContactIDsPage, ContactMetadata, ContactNote, ContactNotesPage, CreateContactInput, CreateContactNoteInput, DeleteContactInput, DeleteContactNoteInput, DeletedContact, DeletedContactNote, GetContactInput, GetContactNoteInput, ListContactIDsInput, ListContactNotesInput, SearchContactIDsInput, UpdateContactInput, UpdateContactNoteInput

class Connection:

    __slots__ = ('_list_contact_ids', '_get_contact', '_search_contact_ids', '_create_contact', '_update_contact', '_delete_contact', '_list_contact_notes', '_get_contact_note', '_create_contact_note', '_update_contact_note', '_delete_contact_note', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_contact_ids: Query[ListContactIDsInput, ContactIDsPage],
        get_contact: Query[GetContactInput, ContactMetadata],
        search_contact_ids: Query[SearchContactIDsInput, ContactIDsPage],
        create_contact: Mutation[CreateContactInput, ContactMetadata],
        update_contact: Mutation[UpdateContactInput, ContactMetadata],
        delete_contact: Mutation[DeleteContactInput, DeletedContact],
        list_contact_notes: Query[ListContactNotesInput, ContactNotesPage],
        get_contact_note: Query[GetContactNoteInput, ContactNote],
        create_contact_note: Mutation[CreateContactNoteInput, ContactNote],
        update_contact_note: Mutation[UpdateContactNoteInput, ContactNote],
        delete_contact_note: Mutation[DeleteContactNoteInput, DeletedContactNote],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_contact_ids is None or get_contact is None or search_contact_ids is None or create_contact is None or update_contact is None or delete_contact is None or list_contact_notes is None or get_contact_note is None or create_contact_note is None or update_contact_note is None or delete_contact_note is None:
            raise ValueError("Nimble CRM connection provider and operations are required")
        if list_contact_ids.definition().operation != LIST_CONTACT_IDS_DEFINITION.operation:
            raise ValueError("Nimble CRM connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Nimble CRM connection operation identity differs")
        if search_contact_ids.definition().operation != SEARCH_CONTACT_IDS_DEFINITION.operation:
            raise ValueError("Nimble CRM connection operation identity differs")
        if create_contact.definition().operation != CREATE_CONTACT_DEFINITION.operation:
            raise ValueError("Nimble CRM connection operation identity differs")
        if update_contact.definition().operation != UPDATE_CONTACT_DEFINITION.operation:
            raise ValueError("Nimble CRM connection operation identity differs")
        if delete_contact.definition().operation != DELETE_CONTACT_DEFINITION.operation:
            raise ValueError("Nimble CRM connection operation identity differs")
        if list_contact_notes.definition().operation != LIST_CONTACT_NOTES_DEFINITION.operation:
            raise ValueError("Nimble CRM connection operation identity differs")
        if get_contact_note.definition().operation != GET_CONTACT_NOTE_DEFINITION.operation:
            raise ValueError("Nimble CRM connection operation identity differs")
        if create_contact_note.definition().operation != CREATE_CONTACT_NOTE_DEFINITION.operation:
            raise ValueError("Nimble CRM connection operation identity differs")
        if update_contact_note.definition().operation != UPDATE_CONTACT_NOTE_DEFINITION.operation:
            raise ValueError("Nimble CRM connection operation identity differs")
        if delete_contact_note.definition().operation != DELETE_CONTACT_NOTE_DEFINITION.operation:
            raise ValueError("Nimble CRM connection operation identity differs")
        self.reference = reference
        self._list_contact_ids = list_contact_ids
        self._get_contact = get_contact
        self._search_contact_ids = search_contact_ids
        self._create_contact = create_contact
        self._update_contact = update_contact
        self._delete_contact = delete_contact
        self._list_contact_notes = list_contact_notes
        self._get_contact_note = get_contact_note
        self._create_contact_note = create_contact_note
        self._update_contact_note = update_contact_note
        self._delete_contact_note = delete_contact_note
        self._client = client

    def list_contact_ids(self) -> Query[ListContactIDsInput, ContactIDsPage]:
        return self._list_contact_ids

    def get_contact(self) -> Query[GetContactInput, ContactMetadata]:
        return self._get_contact

    def search_contact_ids(self) -> Query[SearchContactIDsInput, ContactIDsPage]:
        return self._search_contact_ids

    def create_contact(self) -> Mutation[CreateContactInput, ContactMetadata]:
        return self._create_contact

    def update_contact(self) -> Mutation[UpdateContactInput, ContactMetadata]:
        return self._update_contact

    def delete_contact(self) -> Mutation[DeleteContactInput, DeletedContact]:
        return self._delete_contact

    def list_contact_notes(self) -> Query[ListContactNotesInput, ContactNotesPage]:
        return self._list_contact_notes

    def get_contact_note(self) -> Query[GetContactNoteInput, ContactNote]:
        return self._get_contact_note

    def create_contact_note(self) -> Mutation[CreateContactNoteInput, ContactNote]:
        return self._create_contact_note

    def update_contact_note(self) -> Mutation[UpdateContactNoteInput, ContactNote]:
        return self._update_contact_note

    def delete_contact_note(self) -> Mutation[DeleteContactNoteInput, DeletedContactNote]:
        return self._delete_contact_note

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "nimble.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Nimble CRM connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.nimble.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Nimble CRM client is required")
    return Connection(reference, client.list_contact_ids(), client.get_contact(), client.search_contact_ids(), client.create_contact(), client.update_contact(), client.delete_contact(), client.list_contact_notes(), client.get_contact_note(), client.create_contact_note(), client.update_contact_note(), client.delete_contact_note(), client)

setattr(new_connection, '__module__', 'dex_connectors.nimble.connection')


def new_connection_with_operations(
    list_contact_ids: Query[ListContactIDsInput, ContactIDsPage],
    get_contact: Query[GetContactInput, ContactMetadata],
    search_contact_ids: Query[SearchContactIDsInput, ContactIDsPage],
    create_contact: Mutation[CreateContactInput, ContactMetadata],
    update_contact: Mutation[UpdateContactInput, ContactMetadata],
    delete_contact: Mutation[DeleteContactInput, DeletedContact],
    list_contact_notes: Query[ListContactNotesInput, ContactNotesPage],
    get_contact_note: Query[GetContactNoteInput, ContactNote],
    create_contact_note: Mutation[CreateContactNoteInput, ContactNote],
    update_contact_note: Mutation[UpdateContactNoteInput, ContactNote],
    delete_contact_note: Mutation[DeleteContactNoteInput, DeletedContactNote],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_contact_ids, get_contact, search_contact_ids, create_contact, update_contact, delete_contact, list_contact_notes, get_contact_note, create_contact_note, update_contact_note, delete_contact_note)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.nimble.connection')


class CredentialMaterialError(ValueError):
    "Stored Nimble CRM credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Nimble CRM stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Nimble CRM stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Nimble CRM credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Nimble CRM credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Nimble CRM connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Nimble CRM project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Nimble CRM project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.nimble.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Nimble CRM configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Nimble CRM configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Nimble CRM configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Nimble CRM configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
