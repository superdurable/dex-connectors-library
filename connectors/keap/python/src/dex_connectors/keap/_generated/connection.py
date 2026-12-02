# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_COMPANY_DEFINITION, GET_CONTACT_DEFINITION, GET_CONTACT_NOTE_DEFINITION, GET_ORDER_DEFINITION, GET_PRODUCT_DEFINITION, LIST_COMPANIES_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_NOTES_DEFINITION, LIST_CONTACT_TAGS_DEFINITION, LIST_EMAILS_DEFINITION, LIST_FILES_DEFINITION, LIST_ORDERS_DEFINITION, LIST_PRODUCTS_DEFINITION
from ..models import CompaniesPage, CompanyIDInput, CompanyProfile, ContactNote, ContactNoteIDInput, ContactNotesPage, ContactProfile, ContactTagsPage, ContactsPage, EmailsPage, FilesPage, GetContactInput, ListCompaniesInput, ListContactNotesInput, ListContactTagsInput, ListContactsInput, ListEmailsInput, ListFilesInput, ListOrdersInput, ListProductsInput, OrderIDInput, OrderProfile, OrdersPage, ProductIDInput, ProductProfile, ProductsPage

class Connection:

    __slots__ = ('_get_contact', '_list_contacts', '_get_company', '_list_companies', '_get_contact_note', '_list_contact_notes', '_list_contact_tags', '_get_order', '_list_orders', '_get_product', '_list_products', '_list_emails', '_list_files', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_contact: Query[GetContactInput, ContactProfile],
        list_contacts: Query[ListContactsInput, ContactsPage],
        get_company: Query[CompanyIDInput, CompanyProfile],
        list_companies: Query[ListCompaniesInput, CompaniesPage],
        get_contact_note: Query[ContactNoteIDInput, ContactNote],
        list_contact_notes: Query[ListContactNotesInput, ContactNotesPage],
        list_contact_tags: Query[ListContactTagsInput, ContactTagsPage],
        get_order: Query[OrderIDInput, OrderProfile],
        list_orders: Query[ListOrdersInput, OrdersPage],
        get_product: Query[ProductIDInput, ProductProfile],
        list_products: Query[ListProductsInput, ProductsPage],
        list_emails: Query[ListEmailsInput, EmailsPage],
        list_files: Query[ListFilesInput, FilesPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_contact is None or list_contacts is None or get_company is None or list_companies is None or get_contact_note is None or list_contact_notes is None or list_contact_tags is None or get_order is None or list_orders is None or get_product is None or list_products is None or list_emails is None or list_files is None:
            raise ValueError("Keap connection provider and operations are required")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if get_company.definition().operation != GET_COMPANY_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_companies.definition().operation != LIST_COMPANIES_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if get_contact_note.definition().operation != GET_CONTACT_NOTE_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_contact_notes.definition().operation != LIST_CONTACT_NOTES_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_contact_tags.definition().operation != LIST_CONTACT_TAGS_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if get_order.definition().operation != GET_ORDER_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_orders.definition().operation != LIST_ORDERS_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if get_product.definition().operation != GET_PRODUCT_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_products.definition().operation != LIST_PRODUCTS_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_emails.definition().operation != LIST_EMAILS_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_files.definition().operation != LIST_FILES_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        self.reference = reference
        self._get_contact = get_contact
        self._list_contacts = list_contacts
        self._get_company = get_company
        self._list_companies = list_companies
        self._get_contact_note = get_contact_note
        self._list_contact_notes = list_contact_notes
        self._list_contact_tags = list_contact_tags
        self._get_order = get_order
        self._list_orders = list_orders
        self._get_product = get_product
        self._list_products = list_products
        self._list_emails = list_emails
        self._list_files = list_files
        self._client = client

    def get_contact(self) -> Query[GetContactInput, ContactProfile]:
        return self._get_contact

    def list_contacts(self) -> Query[ListContactsInput, ContactsPage]:
        return self._list_contacts

    def get_company(self) -> Query[CompanyIDInput, CompanyProfile]:
        return self._get_company

    def list_companies(self) -> Query[ListCompaniesInput, CompaniesPage]:
        return self._list_companies

    def get_contact_note(self) -> Query[ContactNoteIDInput, ContactNote]:
        return self._get_contact_note

    def list_contact_notes(self) -> Query[ListContactNotesInput, ContactNotesPage]:
        return self._list_contact_notes

    def list_contact_tags(self) -> Query[ListContactTagsInput, ContactTagsPage]:
        return self._list_contact_tags

    def get_order(self) -> Query[OrderIDInput, OrderProfile]:
        return self._get_order

    def list_orders(self) -> Query[ListOrdersInput, OrdersPage]:
        return self._list_orders

    def get_product(self) -> Query[ProductIDInput, ProductProfile]:
        return self._get_product

    def list_products(self) -> Query[ListProductsInput, ProductsPage]:
        return self._list_products

    def list_emails(self) -> Query[ListEmailsInput, EmailsPage]:
        return self._list_emails

    def list_files(self) -> Query[ListFilesInput, FilesPage]:
        return self._list_files

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "keap.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Keap connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.keap.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Keap client is required")
    return Connection(reference, client.get_contact(), client.list_contacts(), client.get_company(), client.list_companies(), client.get_contact_note(), client.list_contact_notes(), client.list_contact_tags(), client.get_order(), client.list_orders(), client.get_product(), client.list_products(), client.list_emails(), client.list_files(), client)

setattr(new_connection, '__module__', 'dex_connectors.keap.connection')


def new_connection_with_operations(
    get_contact: Query[GetContactInput, ContactProfile],
    list_contacts: Query[ListContactsInput, ContactsPage],
    get_company: Query[CompanyIDInput, CompanyProfile],
    list_companies: Query[ListCompaniesInput, CompaniesPage],
    get_contact_note: Query[ContactNoteIDInput, ContactNote],
    list_contact_notes: Query[ListContactNotesInput, ContactNotesPage],
    list_contact_tags: Query[ListContactTagsInput, ContactTagsPage],
    get_order: Query[OrderIDInput, OrderProfile],
    list_orders: Query[ListOrdersInput, OrdersPage],
    get_product: Query[ProductIDInput, ProductProfile],
    list_products: Query[ListProductsInput, ProductsPage],
    list_emails: Query[ListEmailsInput, EmailsPage],
    list_files: Query[ListFilesInput, FilesPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_contact, list_contacts, get_company, list_companies, get_contact_note, list_contact_notes, list_contact_tags, get_order, list_orders, get_product, list_products, list_emails, list_files)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.keap.connection')


class CredentialMaterialError(ValueError):
    "Stored Keap credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Keap stored credential does not match the connector credential fields")
        if set(material) - set(('personalAccessToken',)):
            raise CredentialMaterialError("Keap stored credential does not match the connector credential fields")
        personal_access_token = material.get("personalAccessToken")
        if personal_access_token is not None and not (isinstance(personal_access_token, str)):
            raise CredentialMaterialError("Keap credential personalAccessToken has an invalid type")
        if not personal_access_token:
            raise CredentialMaterialError("Keap credential personalAccessToken is required")
        return Credentials(SecretString(personal_access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Keap connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Keap project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Keap project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.keap.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Keap configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Keap configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Keap configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Keap configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
