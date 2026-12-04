# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, APPROVE_INVOICE_DEFINITION, ARCHIVE_PRODUCT_DEFINITION, CREATE_CUSTOMER_DEFINITION, CREATE_INVOICE_DEFINITION, CREATE_PRODUCT_DEFINITION, DELETE_CUSTOMER_DEFINITION, DELETE_INVOICE_DEFINITION, GET_CUSTOMER_DEFINITION, GET_INVOICE_DEFINITION, GET_PRODUCT_DEFINITION, LIST_CUSTOMERS_DEFINITION, LIST_INVOICES_DEFINITION, LIST_PRODUCTS_DEFINITION, SEND_INVOICE_DEFINITION, UPDATE_CUSTOMER_DEFINITION, UPDATE_INVOICE_DEFINITION, UPDATE_PRODUCT_DEFINITION
from ..models import ApproveInvoiceInput, ArchiveProductInput, CreateCustomerInput, CreateInvoiceInput, CreateProductInput, CustomerPage, CustomerProfile, DeleteCustomerInput, DeleteInvoiceInput, DeletedCustomer, DeletedInvoice, GetCustomerInput, GetInvoiceInput, GetProductInput, InvoicePage, InvoiceProfile, ListCustomersInput, ListInvoicesInput, ListProductsInput, ProductPage, ProductProfile, SendInvoiceInput, SentInvoice, UpdateCustomerInput, UpdateInvoiceInput, UpdateProductInput

class Connection:

    __slots__ = ('_get_customer', '_list_customers', '_create_customer', '_update_customer', '_delete_customer', '_list_products', '_get_product', '_create_product', '_update_product', '_archive_product', '_list_invoices', '_get_invoice', '_create_invoice', '_update_invoice', '_approve_invoice', '_delete_invoice', '_send_invoice', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_customer: Query[GetCustomerInput, CustomerProfile],
        list_customers: Query[ListCustomersInput, CustomerPage],
        create_customer: Mutation[CreateCustomerInput, CustomerProfile],
        update_customer: Mutation[UpdateCustomerInput, CustomerProfile],
        delete_customer: Mutation[DeleteCustomerInput, DeletedCustomer],
        list_products: Query[ListProductsInput, ProductPage],
        get_product: Query[GetProductInput, ProductProfile],
        create_product: Mutation[CreateProductInput, ProductProfile],
        update_product: Mutation[UpdateProductInput, ProductProfile],
        archive_product: Mutation[ArchiveProductInput, ProductProfile],
        list_invoices: Query[ListInvoicesInput, InvoicePage],
        get_invoice: Query[GetInvoiceInput, InvoiceProfile],
        create_invoice: Mutation[CreateInvoiceInput, InvoiceProfile],
        update_invoice: Mutation[UpdateInvoiceInput, InvoiceProfile],
        approve_invoice: Mutation[ApproveInvoiceInput, InvoiceProfile],
        delete_invoice: Mutation[DeleteInvoiceInput, DeletedInvoice],
        send_invoice: Mutation[SendInvoiceInput, SentInvoice],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_customer is None or list_customers is None or create_customer is None or update_customer is None or delete_customer is None or list_products is None or get_product is None or create_product is None or update_product is None or archive_product is None or list_invoices is None or get_invoice is None or create_invoice is None or update_invoice is None or approve_invoice is None or delete_invoice is None or send_invoice is None:
            raise ValueError("Wave connection provider and operations are required")
        if get_customer.definition().operation != GET_CUSTOMER_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if list_customers.definition().operation != LIST_CUSTOMERS_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if create_customer.definition().operation != CREATE_CUSTOMER_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if update_customer.definition().operation != UPDATE_CUSTOMER_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if delete_customer.definition().operation != DELETE_CUSTOMER_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if list_products.definition().operation != LIST_PRODUCTS_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if get_product.definition().operation != GET_PRODUCT_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if create_product.definition().operation != CREATE_PRODUCT_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if update_product.definition().operation != UPDATE_PRODUCT_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if archive_product.definition().operation != ARCHIVE_PRODUCT_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if list_invoices.definition().operation != LIST_INVOICES_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if get_invoice.definition().operation != GET_INVOICE_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if create_invoice.definition().operation != CREATE_INVOICE_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if update_invoice.definition().operation != UPDATE_INVOICE_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if approve_invoice.definition().operation != APPROVE_INVOICE_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if delete_invoice.definition().operation != DELETE_INVOICE_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        if send_invoice.definition().operation != SEND_INVOICE_DEFINITION.operation:
            raise ValueError("Wave connection operation identity differs")
        self.reference = reference
        self._get_customer = get_customer
        self._list_customers = list_customers
        self._create_customer = create_customer
        self._update_customer = update_customer
        self._delete_customer = delete_customer
        self._list_products = list_products
        self._get_product = get_product
        self._create_product = create_product
        self._update_product = update_product
        self._archive_product = archive_product
        self._list_invoices = list_invoices
        self._get_invoice = get_invoice
        self._create_invoice = create_invoice
        self._update_invoice = update_invoice
        self._approve_invoice = approve_invoice
        self._delete_invoice = delete_invoice
        self._send_invoice = send_invoice
        self._client = client

    def get_customer(self) -> Query[GetCustomerInput, CustomerProfile]:
        return self._get_customer

    def list_customers(self) -> Query[ListCustomersInput, CustomerPage]:
        return self._list_customers

    def create_customer(self) -> Mutation[CreateCustomerInput, CustomerProfile]:
        return self._create_customer

    def update_customer(self) -> Mutation[UpdateCustomerInput, CustomerProfile]:
        return self._update_customer

    def delete_customer(self) -> Mutation[DeleteCustomerInput, DeletedCustomer]:
        return self._delete_customer

    def list_products(self) -> Query[ListProductsInput, ProductPage]:
        return self._list_products

    def get_product(self) -> Query[GetProductInput, ProductProfile]:
        return self._get_product

    def create_product(self) -> Mutation[CreateProductInput, ProductProfile]:
        return self._create_product

    def update_product(self) -> Mutation[UpdateProductInput, ProductProfile]:
        return self._update_product

    def archive_product(self) -> Mutation[ArchiveProductInput, ProductProfile]:
        return self._archive_product

    def list_invoices(self) -> Query[ListInvoicesInput, InvoicePage]:
        return self._list_invoices

    def get_invoice(self) -> Query[GetInvoiceInput, InvoiceProfile]:
        return self._get_invoice

    def create_invoice(self) -> Mutation[CreateInvoiceInput, InvoiceProfile]:
        return self._create_invoice

    def update_invoice(self) -> Mutation[UpdateInvoiceInput, InvoiceProfile]:
        return self._update_invoice

    def approve_invoice(self) -> Mutation[ApproveInvoiceInput, InvoiceProfile]:
        return self._approve_invoice

    def delete_invoice(self) -> Mutation[DeleteInvoiceInput, DeletedInvoice]:
        return self._delete_invoice

    def send_invoice(self) -> Mutation[SendInvoiceInput, SentInvoice]:
        return self._send_invoice

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "wave.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Wave connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.wave.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Wave client is required")
    return Connection(reference, client.get_customer(), client.list_customers(), client.create_customer(), client.update_customer(), client.delete_customer(), client.list_products(), client.get_product(), client.create_product(), client.update_product(), client.archive_product(), client.list_invoices(), client.get_invoice(), client.create_invoice(), client.update_invoice(), client.approve_invoice(), client.delete_invoice(), client.send_invoice(), client)

setattr(new_connection, '__module__', 'dex_connectors.wave.connection')


def new_connection_with_operations(
    get_customer: Query[GetCustomerInput, CustomerProfile],
    list_customers: Query[ListCustomersInput, CustomerPage],
    create_customer: Mutation[CreateCustomerInput, CustomerProfile],
    update_customer: Mutation[UpdateCustomerInput, CustomerProfile],
    delete_customer: Mutation[DeleteCustomerInput, DeletedCustomer],
    list_products: Query[ListProductsInput, ProductPage],
    get_product: Query[GetProductInput, ProductProfile],
    create_product: Mutation[CreateProductInput, ProductProfile],
    update_product: Mutation[UpdateProductInput, ProductProfile],
    archive_product: Mutation[ArchiveProductInput, ProductProfile],
    list_invoices: Query[ListInvoicesInput, InvoicePage],
    get_invoice: Query[GetInvoiceInput, InvoiceProfile],
    create_invoice: Mutation[CreateInvoiceInput, InvoiceProfile],
    update_invoice: Mutation[UpdateInvoiceInput, InvoiceProfile],
    approve_invoice: Mutation[ApproveInvoiceInput, InvoiceProfile],
    delete_invoice: Mutation[DeleteInvoiceInput, DeletedInvoice],
    send_invoice: Mutation[SendInvoiceInput, SentInvoice],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_customer, list_customers, create_customer, update_customer, delete_customer, list_products, get_product, create_product, update_product, archive_product, list_invoices, get_invoice, create_invoice, update_invoice, approve_invoice, delete_invoice, send_invoice)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.wave.connection')


class CredentialMaterialError(ValueError):
    "Stored Wave credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Wave stored credential does not match the connector credential fields")
        if set(material) - set(('accessToken',)):
            raise CredentialMaterialError("Wave stored credential does not match the connector credential fields")
        access_token = material.get("accessToken")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("Wave credential accessToken has an invalid type")
        if not access_token:
            raise CredentialMaterialError("Wave credential accessToken is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Wave connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Wave project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Wave project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.wave.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Wave configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Wave configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Wave configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Wave configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
