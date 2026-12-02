# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CANCEL_PAYMENT_DEFINITION, COMPLETE_PAYMENT_DEFINITION, CREATE_PAYMENT_DEFINITION, GET_CATALOG_OBJECT_DEFINITION, GET_CUSTOMER_DEFINITION, GET_INVOICE_DEFINITION, GET_LOCATION_DEFINITION, GET_ORDER_DEFINITION, GET_PAYMENT_DEFINITION, GET_REFUND_DEFINITION, LIST_CATALOG_OBJECTS_DEFINITION, LIST_CUSTOMERS_DEFINITION, LIST_INVOICES_DEFINITION, LIST_LOCATIONS_DEFINITION, LIST_PAYMENTS_DEFINITION, LIST_REFUNDS_DEFINITION, REFUND_PAYMENT_DEFINITION, RETRIEVE_INVENTORY_COUNT_DEFINITION, SEARCH_CATALOG_OBJECTS_DEFINITION, SEARCH_CUSTOMERS_DEFINITION, SEARCH_ORDERS_DEFINITION, UPDATE_PAYMENT_DEFINITION
from ..models import CancelPaymentInput, CatalogObject, CatalogPage, CompletePaymentInput, CreatePaymentInput, Customer, CustomerPage, GetCatalogObjectInput, GetCustomerInput, GetInvoiceInput, GetLocationInput, GetOrderInput, GetPaymentInput, GetRefundInput, InventoryCounts, Invoice, InvoicePage, ListCatalogObjectsInput, ListCustomersInput, ListInvoicesInput, ListLocationsInput, ListPaymentsInput, ListRefundsInput, Location, LocationList, Order, OrderPage, Payment, PaymentPage, Refund, RefundPage, RefundPaymentInput, RetrieveInventoryCountInput, SearchCatalogObjectsInput, SearchCustomersInput, SearchOrdersInput, UpdatePaymentInput

class Connection:

    __slots__ = ('_list_payments', '_get_payment', '_create_payment', '_update_payment', '_cancel_payment', '_complete_payment', '_list_refunds', '_get_refund', '_refund_payment', '_list_customers', '_search_customers', '_get_customer', '_search_orders', '_get_order', '_list_catalog_objects', '_search_catalog_objects', '_get_catalog_object', '_retrieve_inventory_count', '_list_invoices', '_get_invoice', '_list_locations', '_get_location', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_payments: Query[ListPaymentsInput, PaymentPage],
        get_payment: Query[GetPaymentInput, Payment],
        create_payment: Mutation[CreatePaymentInput, Payment],
        update_payment: Mutation[UpdatePaymentInput, Payment],
        cancel_payment: Mutation[CancelPaymentInput, Payment],
        complete_payment: Mutation[CompletePaymentInput, Payment],
        list_refunds: Query[ListRefundsInput, RefundPage],
        get_refund: Query[GetRefundInput, Refund],
        refund_payment: Mutation[RefundPaymentInput, Refund],
        list_customers: Query[ListCustomersInput, CustomerPage],
        search_customers: Query[SearchCustomersInput, CustomerPage],
        get_customer: Query[GetCustomerInput, Customer],
        search_orders: Query[SearchOrdersInput, OrderPage],
        get_order: Query[GetOrderInput, Order],
        list_catalog_objects: Query[ListCatalogObjectsInput, CatalogPage],
        search_catalog_objects: Query[SearchCatalogObjectsInput, CatalogPage],
        get_catalog_object: Query[GetCatalogObjectInput, CatalogObject],
        retrieve_inventory_count: Query[RetrieveInventoryCountInput, InventoryCounts],
        list_invoices: Query[ListInvoicesInput, InvoicePage],
        get_invoice: Query[GetInvoiceInput, Invoice],
        list_locations: Query[ListLocationsInput, LocationList],
        get_location: Query[GetLocationInput, Location],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_payments is None or get_payment is None or create_payment is None or update_payment is None or cancel_payment is None or complete_payment is None or list_refunds is None or get_refund is None or refund_payment is None or list_customers is None or search_customers is None or get_customer is None or search_orders is None or get_order is None or list_catalog_objects is None or search_catalog_objects is None or get_catalog_object is None or retrieve_inventory_count is None or list_invoices is None or get_invoice is None or list_locations is None or get_location is None:
            raise ValueError("Square connection provider and operations are required")
        if list_payments.definition().operation != LIST_PAYMENTS_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if get_payment.definition().operation != GET_PAYMENT_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if create_payment.definition().operation != CREATE_PAYMENT_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if update_payment.definition().operation != UPDATE_PAYMENT_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if cancel_payment.definition().operation != CANCEL_PAYMENT_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if complete_payment.definition().operation != COMPLETE_PAYMENT_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if list_refunds.definition().operation != LIST_REFUNDS_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if get_refund.definition().operation != GET_REFUND_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if refund_payment.definition().operation != REFUND_PAYMENT_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if list_customers.definition().operation != LIST_CUSTOMERS_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if search_customers.definition().operation != SEARCH_CUSTOMERS_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if get_customer.definition().operation != GET_CUSTOMER_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if search_orders.definition().operation != SEARCH_ORDERS_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if get_order.definition().operation != GET_ORDER_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if list_catalog_objects.definition().operation != LIST_CATALOG_OBJECTS_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if search_catalog_objects.definition().operation != SEARCH_CATALOG_OBJECTS_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if get_catalog_object.definition().operation != GET_CATALOG_OBJECT_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if retrieve_inventory_count.definition().operation != RETRIEVE_INVENTORY_COUNT_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if list_invoices.definition().operation != LIST_INVOICES_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if get_invoice.definition().operation != GET_INVOICE_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if list_locations.definition().operation != LIST_LOCATIONS_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        if get_location.definition().operation != GET_LOCATION_DEFINITION.operation:
            raise ValueError("Square connection operation identity differs")
        self.reference = reference
        self._list_payments = list_payments
        self._get_payment = get_payment
        self._create_payment = create_payment
        self._update_payment = update_payment
        self._cancel_payment = cancel_payment
        self._complete_payment = complete_payment
        self._list_refunds = list_refunds
        self._get_refund = get_refund
        self._refund_payment = refund_payment
        self._list_customers = list_customers
        self._search_customers = search_customers
        self._get_customer = get_customer
        self._search_orders = search_orders
        self._get_order = get_order
        self._list_catalog_objects = list_catalog_objects
        self._search_catalog_objects = search_catalog_objects
        self._get_catalog_object = get_catalog_object
        self._retrieve_inventory_count = retrieve_inventory_count
        self._list_invoices = list_invoices
        self._get_invoice = get_invoice
        self._list_locations = list_locations
        self._get_location = get_location
        self._client = client

    def list_payments(self) -> Query[ListPaymentsInput, PaymentPage]:
        return self._list_payments

    def get_payment(self) -> Query[GetPaymentInput, Payment]:
        return self._get_payment

    def create_payment(self) -> Mutation[CreatePaymentInput, Payment]:
        return self._create_payment

    def update_payment(self) -> Mutation[UpdatePaymentInput, Payment]:
        return self._update_payment

    def cancel_payment(self) -> Mutation[CancelPaymentInput, Payment]:
        return self._cancel_payment

    def complete_payment(self) -> Mutation[CompletePaymentInput, Payment]:
        return self._complete_payment

    def list_refunds(self) -> Query[ListRefundsInput, RefundPage]:
        return self._list_refunds

    def get_refund(self) -> Query[GetRefundInput, Refund]:
        return self._get_refund

    def refund_payment(self) -> Mutation[RefundPaymentInput, Refund]:
        return self._refund_payment

    def list_customers(self) -> Query[ListCustomersInput, CustomerPage]:
        return self._list_customers

    def search_customers(self) -> Query[SearchCustomersInput, CustomerPage]:
        return self._search_customers

    def get_customer(self) -> Query[GetCustomerInput, Customer]:
        return self._get_customer

    def search_orders(self) -> Query[SearchOrdersInput, OrderPage]:
        return self._search_orders

    def get_order(self) -> Query[GetOrderInput, Order]:
        return self._get_order

    def list_catalog_objects(self) -> Query[ListCatalogObjectsInput, CatalogPage]:
        return self._list_catalog_objects

    def search_catalog_objects(self) -> Query[SearchCatalogObjectsInput, CatalogPage]:
        return self._search_catalog_objects

    def get_catalog_object(self) -> Query[GetCatalogObjectInput, CatalogObject]:
        return self._get_catalog_object

    def retrieve_inventory_count(self) -> Query[RetrieveInventoryCountInput, InventoryCounts]:
        return self._retrieve_inventory_count

    def list_invoices(self) -> Query[ListInvoicesInput, InvoicePage]:
        return self._list_invoices

    def get_invoice(self) -> Query[GetInvoiceInput, Invoice]:
        return self._get_invoice

    def list_locations(self) -> Query[ListLocationsInput, LocationList]:
        return self._list_locations

    def get_location(self) -> Query[GetLocationInput, Location]:
        return self._get_location

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "square.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Square connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.square.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Square client is required")
    return Connection(reference, client.list_payments(), client.get_payment(), client.create_payment(), client.update_payment(), client.cancel_payment(), client.complete_payment(), client.list_refunds(), client.get_refund(), client.refund_payment(), client.list_customers(), client.search_customers(), client.get_customer(), client.search_orders(), client.get_order(), client.list_catalog_objects(), client.search_catalog_objects(), client.get_catalog_object(), client.retrieve_inventory_count(), client.list_invoices(), client.get_invoice(), client.list_locations(), client.get_location(), client)

setattr(new_connection, '__module__', 'dex_connectors.square.connection')


def new_connection_with_operations(
    list_payments: Query[ListPaymentsInput, PaymentPage],
    get_payment: Query[GetPaymentInput, Payment],
    create_payment: Mutation[CreatePaymentInput, Payment],
    update_payment: Mutation[UpdatePaymentInput, Payment],
    cancel_payment: Mutation[CancelPaymentInput, Payment],
    complete_payment: Mutation[CompletePaymentInput, Payment],
    list_refunds: Query[ListRefundsInput, RefundPage],
    get_refund: Query[GetRefundInput, Refund],
    refund_payment: Mutation[RefundPaymentInput, Refund],
    list_customers: Query[ListCustomersInput, CustomerPage],
    search_customers: Query[SearchCustomersInput, CustomerPage],
    get_customer: Query[GetCustomerInput, Customer],
    search_orders: Query[SearchOrdersInput, OrderPage],
    get_order: Query[GetOrderInput, Order],
    list_catalog_objects: Query[ListCatalogObjectsInput, CatalogPage],
    search_catalog_objects: Query[SearchCatalogObjectsInput, CatalogPage],
    get_catalog_object: Query[GetCatalogObjectInput, CatalogObject],
    retrieve_inventory_count: Query[RetrieveInventoryCountInput, InventoryCounts],
    list_invoices: Query[ListInvoicesInput, InvoicePage],
    get_invoice: Query[GetInvoiceInput, Invoice],
    list_locations: Query[ListLocationsInput, LocationList],
    get_location: Query[GetLocationInput, Location],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_payments, get_payment, create_payment, update_payment, cancel_payment, complete_payment, list_refunds, get_refund, refund_payment, list_customers, search_customers, get_customer, search_orders, get_order, list_catalog_objects, search_catalog_objects, get_catalog_object, retrieve_inventory_count, list_invoices, get_invoice, list_locations, get_location)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.square.connection')


class CredentialMaterialError(ValueError):
    "Stored Square credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Square stored credential does not match the connector credential fields")
        if set(material) - set(('access_token',)):
            raise CredentialMaterialError("Square stored credential does not match the connector credential fields")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("Square credential access_token has an invalid type")
        if not access_token:
            raise CredentialMaterialError("Square credential access_token is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Square connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Square project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Square project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.square.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Square configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Square configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Square configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Square configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
