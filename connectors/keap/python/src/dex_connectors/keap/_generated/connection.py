# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, APPLY_CONTACT_TAG_DEFINITION, CREATE_COMPANY_DEFINITION, CREATE_CONTACT_NOTE_DEFINITION, CREATE_EMAIL_RECORD_DEFINITION, CREATE_ORDER_DEFINITION, CREATE_PRODUCT_DEFINITION, DELETE_COMPANY_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_CONTACT_NOTE_DEFINITION, DELETE_EMAIL_RECORD_DEFINITION, DELETE_FILE_DEFINITION, DELETE_ORDER_DEFINITION, DELETE_PRODUCT_DEFINITION, GET_COMPANY_DEFINITION, GET_CONTACT_DEFINITION, GET_CONTACT_NOTE_DEFINITION, GET_ORDER_DEFINITION, GET_PRODUCT_DEFINITION, LIST_COMPANIES_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_CONTACT_NOTES_DEFINITION, LIST_CONTACT_TAGS_DEFINITION, LIST_EMAILS_DEFINITION, LIST_FILES_DEFINITION, LIST_ORDERS_DEFINITION, LIST_PRODUCTS_DEFINITION, REMOVE_CONTACT_TAG_DEFINITION, SEND_EMAIL_DEFINITION, UPDATE_COMPANY_DEFINITION, UPDATE_CONTACT_NOTE_DEFINITION, UPDATE_ORDER_TITLE_DEFINITION, UPDATE_PRODUCT_DEFINITION, UPSERT_CONTACT_DEFINITION
from ..models import CompaniesPage, CompanyDeletion, CompanyIDInput, CompanyNameInput, CompanyProfile, ContactDeletion, ContactNote, ContactNoteDeletion, ContactNoteIDInput, ContactNotesPage, ContactProfile, ContactTagChange, ContactTagInput, ContactTagsPage, ContactsPage, CreateContactNoteInput, CreateEmailRecordInput, CreateOrderInput, CreateProductInput, EmailRecord, EmailRecordDeletion, EmailRecordIDInput, EmailSendReceipt, EmailsPage, FileDeletion, FileIDInput, FilesPage, GetContactInput, ListCompaniesInput, ListContactNotesInput, ListContactTagsInput, ListContactsInput, ListEmailsInput, ListFilesInput, ListOrdersInput, ListProductsInput, OrderDeletion, OrderIDInput, OrderProfile, OrdersPage, ProductDeletion, ProductIDInput, ProductProfile, ProductsPage, SendEmailInput, UpdateCompanyInput, UpdateContactNoteInput, UpdateOrderTitleInput, UpdateProductInput, UpsertContactInput

class Connection:

    __slots__ = ('_get_contact', '_list_contacts', '_upsert_contact', '_delete_contact', '_get_company', '_list_companies', '_create_company', '_update_company', '_delete_company', '_get_contact_note', '_list_contact_notes', '_create_contact_note', '_update_contact_note', '_delete_contact_note', '_list_contact_tags', '_apply_contact_tag', '_remove_contact_tag', '_get_order', '_list_orders', '_create_order', '_update_order_title', '_delete_order', '_get_product', '_list_products', '_create_product', '_update_product', '_delete_product', '_list_emails', '_create_email_record', '_send_email', '_delete_email_record', '_list_files', '_delete_file', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_contact: Query[GetContactInput, ContactProfile],
        list_contacts: Query[ListContactsInput, ContactsPage],
        upsert_contact: Mutation[UpsertContactInput, ContactProfile],
        delete_contact: Mutation[GetContactInput, ContactDeletion],
        get_company: Query[CompanyIDInput, CompanyProfile],
        list_companies: Query[ListCompaniesInput, CompaniesPage],
        create_company: Mutation[CompanyNameInput, CompanyProfile],
        update_company: Mutation[UpdateCompanyInput, CompanyProfile],
        delete_company: Mutation[CompanyIDInput, CompanyDeletion],
        get_contact_note: Query[ContactNoteIDInput, ContactNote],
        list_contact_notes: Query[ListContactNotesInput, ContactNotesPage],
        create_contact_note: Mutation[CreateContactNoteInput, ContactNote],
        update_contact_note: Mutation[UpdateContactNoteInput, ContactNote],
        delete_contact_note: Mutation[ContactNoteIDInput, ContactNoteDeletion],
        list_contact_tags: Query[ListContactTagsInput, ContactTagsPage],
        apply_contact_tag: Mutation[ContactTagInput, ContactTagChange],
        remove_contact_tag: Mutation[ContactTagInput, ContactTagChange],
        get_order: Query[OrderIDInput, OrderProfile],
        list_orders: Query[ListOrdersInput, OrdersPage],
        create_order: Mutation[CreateOrderInput, OrderProfile],
        update_order_title: Mutation[UpdateOrderTitleInput, OrderProfile],
        delete_order: Mutation[OrderIDInput, OrderDeletion],
        get_product: Query[ProductIDInput, ProductProfile],
        list_products: Query[ListProductsInput, ProductsPage],
        create_product: Mutation[CreateProductInput, ProductProfile],
        update_product: Mutation[UpdateProductInput, ProductProfile],
        delete_product: Mutation[ProductIDInput, ProductDeletion],
        list_emails: Query[ListEmailsInput, EmailsPage],
        create_email_record: Mutation[CreateEmailRecordInput, EmailRecord],
        send_email: Mutation[SendEmailInput, EmailSendReceipt],
        delete_email_record: Mutation[EmailRecordIDInput, EmailRecordDeletion],
        list_files: Query[ListFilesInput, FilesPage],
        delete_file: Mutation[FileIDInput, FileDeletion],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_contact is None or list_contacts is None or upsert_contact is None or delete_contact is None or get_company is None or list_companies is None or create_company is None or update_company is None or delete_company is None or get_contact_note is None or list_contact_notes is None or create_contact_note is None or update_contact_note is None or delete_contact_note is None or list_contact_tags is None or apply_contact_tag is None or remove_contact_tag is None or get_order is None or list_orders is None or create_order is None or update_order_title is None or delete_order is None or get_product is None or list_products is None or create_product is None or update_product is None or delete_product is None or list_emails is None or create_email_record is None or send_email is None or delete_email_record is None or list_files is None or delete_file is None:
            raise ValueError("Keap connection provider and operations are required")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if upsert_contact.definition().operation != UPSERT_CONTACT_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if delete_contact.definition().operation != DELETE_CONTACT_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if get_company.definition().operation != GET_COMPANY_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_companies.definition().operation != LIST_COMPANIES_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if create_company.definition().operation != CREATE_COMPANY_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if update_company.definition().operation != UPDATE_COMPANY_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if delete_company.definition().operation != DELETE_COMPANY_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if get_contact_note.definition().operation != GET_CONTACT_NOTE_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_contact_notes.definition().operation != LIST_CONTACT_NOTES_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if create_contact_note.definition().operation != CREATE_CONTACT_NOTE_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if update_contact_note.definition().operation != UPDATE_CONTACT_NOTE_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if delete_contact_note.definition().operation != DELETE_CONTACT_NOTE_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_contact_tags.definition().operation != LIST_CONTACT_TAGS_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if apply_contact_tag.definition().operation != APPLY_CONTACT_TAG_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if remove_contact_tag.definition().operation != REMOVE_CONTACT_TAG_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if get_order.definition().operation != GET_ORDER_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_orders.definition().operation != LIST_ORDERS_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if create_order.definition().operation != CREATE_ORDER_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if update_order_title.definition().operation != UPDATE_ORDER_TITLE_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if delete_order.definition().operation != DELETE_ORDER_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if get_product.definition().operation != GET_PRODUCT_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_products.definition().operation != LIST_PRODUCTS_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if create_product.definition().operation != CREATE_PRODUCT_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if update_product.definition().operation != UPDATE_PRODUCT_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if delete_product.definition().operation != DELETE_PRODUCT_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_emails.definition().operation != LIST_EMAILS_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if create_email_record.definition().operation != CREATE_EMAIL_RECORD_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if send_email.definition().operation != SEND_EMAIL_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if delete_email_record.definition().operation != DELETE_EMAIL_RECORD_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if list_files.definition().operation != LIST_FILES_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        if delete_file.definition().operation != DELETE_FILE_DEFINITION.operation:
            raise ValueError("Keap connection operation identity differs")
        self.reference = reference
        self._get_contact = get_contact
        self._list_contacts = list_contacts
        self._upsert_contact = upsert_contact
        self._delete_contact = delete_contact
        self._get_company = get_company
        self._list_companies = list_companies
        self._create_company = create_company
        self._update_company = update_company
        self._delete_company = delete_company
        self._get_contact_note = get_contact_note
        self._list_contact_notes = list_contact_notes
        self._create_contact_note = create_contact_note
        self._update_contact_note = update_contact_note
        self._delete_contact_note = delete_contact_note
        self._list_contact_tags = list_contact_tags
        self._apply_contact_tag = apply_contact_tag
        self._remove_contact_tag = remove_contact_tag
        self._get_order = get_order
        self._list_orders = list_orders
        self._create_order = create_order
        self._update_order_title = update_order_title
        self._delete_order = delete_order
        self._get_product = get_product
        self._list_products = list_products
        self._create_product = create_product
        self._update_product = update_product
        self._delete_product = delete_product
        self._list_emails = list_emails
        self._create_email_record = create_email_record
        self._send_email = send_email
        self._delete_email_record = delete_email_record
        self._list_files = list_files
        self._delete_file = delete_file
        self._client = client

    def get_contact(self) -> Query[GetContactInput, ContactProfile]:
        return self._get_contact

    def list_contacts(self) -> Query[ListContactsInput, ContactsPage]:
        return self._list_contacts

    def upsert_contact(self) -> Mutation[UpsertContactInput, ContactProfile]:
        return self._upsert_contact

    def delete_contact(self) -> Mutation[GetContactInput, ContactDeletion]:
        return self._delete_contact

    def get_company(self) -> Query[CompanyIDInput, CompanyProfile]:
        return self._get_company

    def list_companies(self) -> Query[ListCompaniesInput, CompaniesPage]:
        return self._list_companies

    def create_company(self) -> Mutation[CompanyNameInput, CompanyProfile]:
        return self._create_company

    def update_company(self) -> Mutation[UpdateCompanyInput, CompanyProfile]:
        return self._update_company

    def delete_company(self) -> Mutation[CompanyIDInput, CompanyDeletion]:
        return self._delete_company

    def get_contact_note(self) -> Query[ContactNoteIDInput, ContactNote]:
        return self._get_contact_note

    def list_contact_notes(self) -> Query[ListContactNotesInput, ContactNotesPage]:
        return self._list_contact_notes

    def create_contact_note(self) -> Mutation[CreateContactNoteInput, ContactNote]:
        return self._create_contact_note

    def update_contact_note(self) -> Mutation[UpdateContactNoteInput, ContactNote]:
        return self._update_contact_note

    def delete_contact_note(self) -> Mutation[ContactNoteIDInput, ContactNoteDeletion]:
        return self._delete_contact_note

    def list_contact_tags(self) -> Query[ListContactTagsInput, ContactTagsPage]:
        return self._list_contact_tags

    def apply_contact_tag(self) -> Mutation[ContactTagInput, ContactTagChange]:
        return self._apply_contact_tag

    def remove_contact_tag(self) -> Mutation[ContactTagInput, ContactTagChange]:
        return self._remove_contact_tag

    def get_order(self) -> Query[OrderIDInput, OrderProfile]:
        return self._get_order

    def list_orders(self) -> Query[ListOrdersInput, OrdersPage]:
        return self._list_orders

    def create_order(self) -> Mutation[CreateOrderInput, OrderProfile]:
        return self._create_order

    def update_order_title(self) -> Mutation[UpdateOrderTitleInput, OrderProfile]:
        return self._update_order_title

    def delete_order(self) -> Mutation[OrderIDInput, OrderDeletion]:
        return self._delete_order

    def get_product(self) -> Query[ProductIDInput, ProductProfile]:
        return self._get_product

    def list_products(self) -> Query[ListProductsInput, ProductsPage]:
        return self._list_products

    def create_product(self) -> Mutation[CreateProductInput, ProductProfile]:
        return self._create_product

    def update_product(self) -> Mutation[UpdateProductInput, ProductProfile]:
        return self._update_product

    def delete_product(self) -> Mutation[ProductIDInput, ProductDeletion]:
        return self._delete_product

    def list_emails(self) -> Query[ListEmailsInput, EmailsPage]:
        return self._list_emails

    def create_email_record(self) -> Mutation[CreateEmailRecordInput, EmailRecord]:
        return self._create_email_record

    def send_email(self) -> Mutation[SendEmailInput, EmailSendReceipt]:
        return self._send_email

    def delete_email_record(self) -> Mutation[EmailRecordIDInput, EmailRecordDeletion]:
        return self._delete_email_record

    def list_files(self) -> Query[ListFilesInput, FilesPage]:
        return self._list_files

    def delete_file(self) -> Mutation[FileIDInput, FileDeletion]:
        return self._delete_file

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
    return Connection(reference, client.get_contact(), client.list_contacts(), client.upsert_contact(), client.delete_contact(), client.get_company(), client.list_companies(), client.create_company(), client.update_company(), client.delete_company(), client.get_contact_note(), client.list_contact_notes(), client.create_contact_note(), client.update_contact_note(), client.delete_contact_note(), client.list_contact_tags(), client.apply_contact_tag(), client.remove_contact_tag(), client.get_order(), client.list_orders(), client.create_order(), client.update_order_title(), client.delete_order(), client.get_product(), client.list_products(), client.create_product(), client.update_product(), client.delete_product(), client.list_emails(), client.create_email_record(), client.send_email(), client.delete_email_record(), client.list_files(), client.delete_file(), client)

setattr(new_connection, '__module__', 'dex_connectors.keap.connection')


def new_connection_with_operations(
    get_contact: Query[GetContactInput, ContactProfile],
    list_contacts: Query[ListContactsInput, ContactsPage],
    upsert_contact: Mutation[UpsertContactInput, ContactProfile],
    delete_contact: Mutation[GetContactInput, ContactDeletion],
    get_company: Query[CompanyIDInput, CompanyProfile],
    list_companies: Query[ListCompaniesInput, CompaniesPage],
    create_company: Mutation[CompanyNameInput, CompanyProfile],
    update_company: Mutation[UpdateCompanyInput, CompanyProfile],
    delete_company: Mutation[CompanyIDInput, CompanyDeletion],
    get_contact_note: Query[ContactNoteIDInput, ContactNote],
    list_contact_notes: Query[ListContactNotesInput, ContactNotesPage],
    create_contact_note: Mutation[CreateContactNoteInput, ContactNote],
    update_contact_note: Mutation[UpdateContactNoteInput, ContactNote],
    delete_contact_note: Mutation[ContactNoteIDInput, ContactNoteDeletion],
    list_contact_tags: Query[ListContactTagsInput, ContactTagsPage],
    apply_contact_tag: Mutation[ContactTagInput, ContactTagChange],
    remove_contact_tag: Mutation[ContactTagInput, ContactTagChange],
    get_order: Query[OrderIDInput, OrderProfile],
    list_orders: Query[ListOrdersInput, OrdersPage],
    create_order: Mutation[CreateOrderInput, OrderProfile],
    update_order_title: Mutation[UpdateOrderTitleInput, OrderProfile],
    delete_order: Mutation[OrderIDInput, OrderDeletion],
    get_product: Query[ProductIDInput, ProductProfile],
    list_products: Query[ListProductsInput, ProductsPage],
    create_product: Mutation[CreateProductInput, ProductProfile],
    update_product: Mutation[UpdateProductInput, ProductProfile],
    delete_product: Mutation[ProductIDInput, ProductDeletion],
    list_emails: Query[ListEmailsInput, EmailsPage],
    create_email_record: Mutation[CreateEmailRecordInput, EmailRecord],
    send_email: Mutation[SendEmailInput, EmailSendReceipt],
    delete_email_record: Mutation[EmailRecordIDInput, EmailRecordDeletion],
    list_files: Query[ListFilesInput, FilesPage],
    delete_file: Mutation[FileIDInput, FileDeletion],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_contact, list_contacts, upsert_contact, delete_contact, get_company, list_companies, create_company, update_company, delete_company, get_contact_note, list_contact_notes, create_contact_note, update_contact_note, delete_contact_note, list_contact_tags, apply_contact_tag, remove_contact_tag, get_order, list_orders, create_order, update_order_title, delete_order, get_product, list_products, create_product, update_product, delete_product, list_emails, create_email_record, send_email, delete_email_record, list_files, delete_file)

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
