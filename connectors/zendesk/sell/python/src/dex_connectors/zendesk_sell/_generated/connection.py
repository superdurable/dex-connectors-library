# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_LEAD_DEFINITION, CREATE_RECORD_DEFINITION, DELETE_LEAD_DEFINITION, DELETE_RECORD_DEFINITION, GET_LEAD_DEFINITION, GET_RECORD_DEFINITION, LIST_LEADS_DEFINITION, LIST_RECORDS_DEFINITION, UPDATE_LEAD_DEFINITION, UPDATE_RECORD_DEFINITION
from ..models import CreateLeadInput, CreateRecordInput, DeleteLeadInput, DeleteLeadOutput, DeleteRecordInput, DeleteRecordOutput, GetLeadInput, GetRecordInput, LeadMetadata, LeadsPage, ListLeadsInput, ListRecordsInput, RecordsPage, SellRecord, UpdateLeadInput, UpdateRecordInput

class Connection:

    __slots__ = ('_list_records', '_get_record', '_create_record', '_update_record', '_delete_record', '_create_lead', '_update_lead', '_delete_lead', '_list_leads', '_get_lead', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_records: Query[ListRecordsInput, RecordsPage],
        get_record: Query[GetRecordInput, SellRecord],
        create_record: Mutation[CreateRecordInput, SellRecord],
        update_record: Mutation[UpdateRecordInput, SellRecord],
        delete_record: Mutation[DeleteRecordInput, DeleteRecordOutput],
        create_lead: Mutation[CreateLeadInput, LeadMetadata],
        update_lead: Mutation[UpdateLeadInput, LeadMetadata],
        delete_lead: Mutation[DeleteLeadInput, DeleteLeadOutput],
        list_leads: Query[ListLeadsInput, LeadsPage],
        get_lead: Query[GetLeadInput, LeadMetadata],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_records is None or get_record is None or create_record is None or update_record is None or delete_record is None or create_lead is None or update_lead is None or delete_lead is None or list_leads is None or get_lead is None:
            raise ValueError("Zendesk Sell connection provider and operations are required")
        if list_records.definition().operation != LIST_RECORDS_DEFINITION.operation:
            raise ValueError("Zendesk Sell connection operation identity differs")
        if get_record.definition().operation != GET_RECORD_DEFINITION.operation:
            raise ValueError("Zendesk Sell connection operation identity differs")
        if create_record.definition().operation != CREATE_RECORD_DEFINITION.operation:
            raise ValueError("Zendesk Sell connection operation identity differs")
        if update_record.definition().operation != UPDATE_RECORD_DEFINITION.operation:
            raise ValueError("Zendesk Sell connection operation identity differs")
        if delete_record.definition().operation != DELETE_RECORD_DEFINITION.operation:
            raise ValueError("Zendesk Sell connection operation identity differs")
        if create_lead.definition().operation != CREATE_LEAD_DEFINITION.operation:
            raise ValueError("Zendesk Sell connection operation identity differs")
        if update_lead.definition().operation != UPDATE_LEAD_DEFINITION.operation:
            raise ValueError("Zendesk Sell connection operation identity differs")
        if delete_lead.definition().operation != DELETE_LEAD_DEFINITION.operation:
            raise ValueError("Zendesk Sell connection operation identity differs")
        if list_leads.definition().operation != LIST_LEADS_DEFINITION.operation:
            raise ValueError("Zendesk Sell connection operation identity differs")
        if get_lead.definition().operation != GET_LEAD_DEFINITION.operation:
            raise ValueError("Zendesk Sell connection operation identity differs")
        self.reference = reference
        self._list_records = list_records
        self._get_record = get_record
        self._create_record = create_record
        self._update_record = update_record
        self._delete_record = delete_record
        self._create_lead = create_lead
        self._update_lead = update_lead
        self._delete_lead = delete_lead
        self._list_leads = list_leads
        self._get_lead = get_lead
        self._client = client

    def list_records(self) -> Query[ListRecordsInput, RecordsPage]:
        return self._list_records

    def get_record(self) -> Query[GetRecordInput, SellRecord]:
        return self._get_record

    def create_record(self) -> Mutation[CreateRecordInput, SellRecord]:
        return self._create_record

    def update_record(self) -> Mutation[UpdateRecordInput, SellRecord]:
        return self._update_record

    def delete_record(self) -> Mutation[DeleteRecordInput, DeleteRecordOutput]:
        return self._delete_record

    def create_lead(self) -> Mutation[CreateLeadInput, LeadMetadata]:
        return self._create_lead

    def update_lead(self) -> Mutation[UpdateLeadInput, LeadMetadata]:
        return self._update_lead

    def delete_lead(self) -> Mutation[DeleteLeadInput, DeleteLeadOutput]:
        return self._delete_lead

    def list_leads(self) -> Query[ListLeadsInput, LeadsPage]:
        return self._list_leads

    def get_lead(self) -> Query[GetLeadInput, LeadMetadata]:
        return self._get_lead

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "zendesk_sell.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Zendesk Sell connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.zendesk_sell.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Zendesk Sell client is required")
    return Connection(reference, client.list_records(), client.get_record(), client.create_record(), client.update_record(), client.delete_record(), client.create_lead(), client.update_lead(), client.delete_lead(), client.list_leads(), client.get_lead(), client)

setattr(new_connection, '__module__', 'dex_connectors.zendesk_sell.connection')


def new_connection_with_operations(
    list_records: Query[ListRecordsInput, RecordsPage],
    get_record: Query[GetRecordInput, SellRecord],
    create_record: Mutation[CreateRecordInput, SellRecord],
    update_record: Mutation[UpdateRecordInput, SellRecord],
    delete_record: Mutation[DeleteRecordInput, DeleteRecordOutput],
    create_lead: Mutation[CreateLeadInput, LeadMetadata],
    update_lead: Mutation[UpdateLeadInput, LeadMetadata],
    delete_lead: Mutation[DeleteLeadInput, DeleteLeadOutput],
    list_leads: Query[ListLeadsInput, LeadsPage],
    get_lead: Query[GetLeadInput, LeadMetadata],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_records, get_record, create_record, update_record, delete_record, create_lead, update_lead, delete_lead, list_leads, get_lead)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.zendesk_sell.connection')


class CredentialMaterialError(ValueError):
    "Stored Zendesk Sell credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Zendesk Sell stored credential does not match the connector credential fields")
        if set(material) - set(('access_token',)):
            raise CredentialMaterialError("Zendesk Sell stored credential does not match the connector credential fields")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("Zendesk Sell credential access_token has an invalid type")
        if not access_token:
            raise CredentialMaterialError("Zendesk Sell credential access_token is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Zendesk Sell connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Zendesk Sell project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Zendesk Sell project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.zendesk_sell.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Zendesk Sell configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Zendesk Sell configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Zendesk Sell configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Zendesk Sell configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
