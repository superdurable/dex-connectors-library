# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_CONTACT_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, CREATE_RECORD_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_OPPORTUNITY_DEFINITION, DELETE_RECORD_DEFINITION, GET_CONTACT_DEFINITION, GET_OPPORTUNITY_DEFINITION, GET_RECORD_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, LIST_RECORDS_DEFINITION, SEARCH_PARTNERS_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_OPPORTUNITY_DEFINITION, UPDATE_RECORD_DEFINITION
from ..models import Contact, ContactsPage, CreateContactInput, CreateOpportunityInput, CreateRecordInput, CreatedContact, CreatedOpportunity, CreatedRecord, DeleteContactInput, DeleteOpportunityInput, DeleteRecordInput, DeletedContact, DeletedOpportunity, DeletedRecord, GetContactInput, GetOpportunityInput, GetRecordInput, ListContactsInput, ListOpportunitiesInput, ListRecordsInput, OpportunitiesPage, Opportunity, PartnerSearchPage, Record, RecordsPage, SearchPartnersInput, UpdateContactInput, UpdateOpportunityInput, UpdateRecordInput, UpdatedContact, UpdatedOpportunity, UpdatedRecord

class Connection:

    __slots__ = ('_search_partners', '_list_contacts', '_get_contact', '_create_contact', '_update_contact', '_delete_contact', '_list_opportunities', '_get_opportunity', '_create_opportunity', '_update_opportunity', '_delete_opportunity', '_list_records', '_get_record', '_create_record', '_update_record', '_delete_record', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        search_partners: Query[SearchPartnersInput, PartnerSearchPage],
        list_contacts: Query[ListContactsInput, ContactsPage],
        get_contact: Query[GetContactInput, Contact],
        create_contact: Mutation[CreateContactInput, CreatedContact],
        update_contact: Mutation[UpdateContactInput, UpdatedContact],
        delete_contact: Mutation[DeleteContactInput, DeletedContact],
        list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
        get_opportunity: Query[GetOpportunityInput, Opportunity],
        create_opportunity: Mutation[CreateOpportunityInput, CreatedOpportunity],
        update_opportunity: Mutation[UpdateOpportunityInput, UpdatedOpportunity],
        delete_opportunity: Mutation[DeleteOpportunityInput, DeletedOpportunity],
        list_records: Query[ListRecordsInput, RecordsPage],
        get_record: Query[GetRecordInput, Record],
        create_record: Mutation[CreateRecordInput, CreatedRecord],
        update_record: Mutation[UpdateRecordInput, UpdatedRecord],
        delete_record: Mutation[DeleteRecordInput, DeletedRecord],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or search_partners is None or list_contacts is None or get_contact is None or create_contact is None or update_contact is None or delete_contact is None or list_opportunities is None or get_opportunity is None or create_opportunity is None or update_opportunity is None or delete_opportunity is None or list_records is None or get_record is None or create_record is None or update_record is None or delete_record is None:
            raise ValueError("Odoo connection provider and operations are required")
        if search_partners.definition().operation != SEARCH_PARTNERS_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if create_contact.definition().operation != CREATE_CONTACT_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if update_contact.definition().operation != UPDATE_CONTACT_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if delete_contact.definition().operation != DELETE_CONTACT_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if list_opportunities.definition().operation != LIST_OPPORTUNITIES_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if get_opportunity.definition().operation != GET_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if create_opportunity.definition().operation != CREATE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if update_opportunity.definition().operation != UPDATE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if delete_opportunity.definition().operation != DELETE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if list_records.definition().operation != LIST_RECORDS_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if get_record.definition().operation != GET_RECORD_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if create_record.definition().operation != CREATE_RECORD_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if update_record.definition().operation != UPDATE_RECORD_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        if delete_record.definition().operation != DELETE_RECORD_DEFINITION.operation:
            raise ValueError("Odoo connection operation identity differs")
        self.reference = reference
        self._search_partners = search_partners
        self._list_contacts = list_contacts
        self._get_contact = get_contact
        self._create_contact = create_contact
        self._update_contact = update_contact
        self._delete_contact = delete_contact
        self._list_opportunities = list_opportunities
        self._get_opportunity = get_opportunity
        self._create_opportunity = create_opportunity
        self._update_opportunity = update_opportunity
        self._delete_opportunity = delete_opportunity
        self._list_records = list_records
        self._get_record = get_record
        self._create_record = create_record
        self._update_record = update_record
        self._delete_record = delete_record
        self._client = client

    def search_partners(self) -> Query[SearchPartnersInput, PartnerSearchPage]:
        return self._search_partners

    def list_contacts(self) -> Query[ListContactsInput, ContactsPage]:
        return self._list_contacts

    def get_contact(self) -> Query[GetContactInput, Contact]:
        return self._get_contact

    def create_contact(self) -> Mutation[CreateContactInput, CreatedContact]:
        return self._create_contact

    def update_contact(self) -> Mutation[UpdateContactInput, UpdatedContact]:
        return self._update_contact

    def delete_contact(self) -> Mutation[DeleteContactInput, DeletedContact]:
        return self._delete_contact

    def list_opportunities(self) -> Query[ListOpportunitiesInput, OpportunitiesPage]:
        return self._list_opportunities

    def get_opportunity(self) -> Query[GetOpportunityInput, Opportunity]:
        return self._get_opportunity

    def create_opportunity(self) -> Mutation[CreateOpportunityInput, CreatedOpportunity]:
        return self._create_opportunity

    def update_opportunity(self) -> Mutation[UpdateOpportunityInput, UpdatedOpportunity]:
        return self._update_opportunity

    def delete_opportunity(self) -> Mutation[DeleteOpportunityInput, DeletedOpportunity]:
        return self._delete_opportunity

    def list_records(self) -> Query[ListRecordsInput, RecordsPage]:
        return self._list_records

    def get_record(self) -> Query[GetRecordInput, Record]:
        return self._get_record

    def create_record(self) -> Mutation[CreateRecordInput, CreatedRecord]:
        return self._create_record

    def update_record(self) -> Mutation[UpdateRecordInput, UpdatedRecord]:
        return self._update_record

    def delete_record(self) -> Mutation[DeleteRecordInput, DeletedRecord]:
        return self._delete_record

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "odoo.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Odoo connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.odoo.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Odoo client is required")
    return Connection(reference, client.search_partners(), client.list_contacts(), client.get_contact(), client.create_contact(), client.update_contact(), client.delete_contact(), client.list_opportunities(), client.get_opportunity(), client.create_opportunity(), client.update_opportunity(), client.delete_opportunity(), client.list_records(), client.get_record(), client.create_record(), client.update_record(), client.delete_record(), client)

setattr(new_connection, '__module__', 'dex_connectors.odoo.connection')


def new_connection_with_operations(
    search_partners: Query[SearchPartnersInput, PartnerSearchPage],
    list_contacts: Query[ListContactsInput, ContactsPage],
    get_contact: Query[GetContactInput, Contact],
    create_contact: Mutation[CreateContactInput, CreatedContact],
    update_contact: Mutation[UpdateContactInput, UpdatedContact],
    delete_contact: Mutation[DeleteContactInput, DeletedContact],
    list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
    get_opportunity: Query[GetOpportunityInput, Opportunity],
    create_opportunity: Mutation[CreateOpportunityInput, CreatedOpportunity],
    update_opportunity: Mutation[UpdateOpportunityInput, UpdatedOpportunity],
    delete_opportunity: Mutation[DeleteOpportunityInput, DeletedOpportunity],
    list_records: Query[ListRecordsInput, RecordsPage],
    get_record: Query[GetRecordInput, Record],
    create_record: Mutation[CreateRecordInput, CreatedRecord],
    update_record: Mutation[UpdateRecordInput, UpdatedRecord],
    delete_record: Mutation[DeleteRecordInput, DeletedRecord],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, search_partners, list_contacts, get_contact, create_contact, update_contact, delete_contact, list_opportunities, get_opportunity, create_opportunity, update_opportunity, delete_opportunity, list_records, get_record, create_record, update_record, delete_record)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.odoo.connection')


class CredentialMaterialError(ValueError):
    "Stored Odoo credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Odoo stored credential does not match the connector credential fields")
        if set(material) - set(('apiKey',)):
            raise CredentialMaterialError("Odoo stored credential does not match the connector credential fields")
        api_key = material.get("apiKey")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Odoo credential apiKey has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Odoo credential apiKey is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Odoo connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Odoo project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Odoo project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.odoo.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "database", "timeout", "maxResponseBytes"}:
        raise ValueError("Odoo configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Odoo configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    else:
        raise ValueError("Odoo configuration baseUrl is required")
    if "database" in value:
        database = value["database"]
        if not (isinstance(database, str)):
            raise ValueError("Odoo configuration database has an invalid type")
        config_arguments['database'] = database
    else:
        raise ValueError("Odoo configuration database is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Odoo configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Odoo configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
