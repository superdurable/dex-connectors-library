# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_RECORD_DEFINITION, DELETE_RECORD_DEFINITION, GET_CONTACT_DEFINITION, GET_RECORD_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_RECORDS_DEFINITION, SEARCH_RECORDS_DEFINITION, UPDATE_RECORD_DEFINITION
from ..models import ContactMetadata, ContactsPage, CreateRecordInput, DeleteRecordInput, DeletedRecord, GetContactInput, GetRecordInput, ListContactsInput, ListRecordsInput, Record, RecordsPage, SearchRecordsInput, UpdateRecordInput

class Connection:

    __slots__ = ('_list_contacts', '_get_contact', '_list_records', '_get_record', '_search_records', '_create_record', '_update_record', '_delete_record', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_contacts: Query[ListContactsInput, ContactsPage],
        get_contact: Query[GetContactInput, ContactMetadata],
        list_records: Query[ListRecordsInput, RecordsPage],
        get_record: Query[GetRecordInput, Record],
        search_records: Query[SearchRecordsInput, RecordsPage],
        create_record: Mutation[CreateRecordInput, Record],
        update_record: Mutation[UpdateRecordInput, Record],
        delete_record: Mutation[DeleteRecordInput, DeletedRecord],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_contacts is None or get_contact is None or list_records is None or get_record is None or search_records is None or create_record is None or update_record is None or delete_record is None:
            raise ValueError("Insightly CRM connection provider and operations are required")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Insightly CRM connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Insightly CRM connection operation identity differs")
        if list_records.definition().operation != LIST_RECORDS_DEFINITION.operation:
            raise ValueError("Insightly CRM connection operation identity differs")
        if get_record.definition().operation != GET_RECORD_DEFINITION.operation:
            raise ValueError("Insightly CRM connection operation identity differs")
        if search_records.definition().operation != SEARCH_RECORDS_DEFINITION.operation:
            raise ValueError("Insightly CRM connection operation identity differs")
        if create_record.definition().operation != CREATE_RECORD_DEFINITION.operation:
            raise ValueError("Insightly CRM connection operation identity differs")
        if update_record.definition().operation != UPDATE_RECORD_DEFINITION.operation:
            raise ValueError("Insightly CRM connection operation identity differs")
        if delete_record.definition().operation != DELETE_RECORD_DEFINITION.operation:
            raise ValueError("Insightly CRM connection operation identity differs")
        self.reference = reference
        self._list_contacts = list_contacts
        self._get_contact = get_contact
        self._list_records = list_records
        self._get_record = get_record
        self._search_records = search_records
        self._create_record = create_record
        self._update_record = update_record
        self._delete_record = delete_record
        self._client = client

    def list_contacts(self) -> Query[ListContactsInput, ContactsPage]:
        return self._list_contacts

    def get_contact(self) -> Query[GetContactInput, ContactMetadata]:
        return self._get_contact

    def list_records(self) -> Query[ListRecordsInput, RecordsPage]:
        return self._list_records

    def get_record(self) -> Query[GetRecordInput, Record]:
        return self._get_record

    def search_records(self) -> Query[SearchRecordsInput, RecordsPage]:
        return self._search_records

    def create_record(self) -> Mutation[CreateRecordInput, Record]:
        return self._create_record

    def update_record(self) -> Mutation[UpdateRecordInput, Record]:
        return self._update_record

    def delete_record(self) -> Mutation[DeleteRecordInput, DeletedRecord]:
        return self._delete_record

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "insightly.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Insightly CRM connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.insightly.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Insightly CRM client is required")
    return Connection(reference, client.list_contacts(), client.get_contact(), client.list_records(), client.get_record(), client.search_records(), client.create_record(), client.update_record(), client.delete_record(), client)

setattr(new_connection, '__module__', 'dex_connectors.insightly.connection')


def new_connection_with_operations(
    list_contacts: Query[ListContactsInput, ContactsPage],
    get_contact: Query[GetContactInput, ContactMetadata],
    list_records: Query[ListRecordsInput, RecordsPage],
    get_record: Query[GetRecordInput, Record],
    search_records: Query[SearchRecordsInput, RecordsPage],
    create_record: Mutation[CreateRecordInput, Record],
    update_record: Mutation[UpdateRecordInput, Record],
    delete_record: Mutation[DeleteRecordInput, DeletedRecord],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_contacts, get_contact, list_records, get_record, search_records, create_record, update_record, delete_record)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.insightly.connection')


class CredentialMaterialError(ValueError):
    "Stored Insightly CRM credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Insightly CRM stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Insightly CRM stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Insightly CRM credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Insightly CRM credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Insightly CRM connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Insightly CRM project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Insightly CRM project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.insightly.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Insightly CRM configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Insightly CRM configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Insightly CRM configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Insightly CRM configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
