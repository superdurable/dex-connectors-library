# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_CUSTOMER_DEFINITION, CREATE_ORDER_DEFINITION, CREATE_PRODUCT_DEFINITION, DELETE_CUSTOMER_DEFINITION, DELETE_ORDER_DEFINITION, DELETE_PRODUCT_DEFINITION, GET_CUSTOMER_DEFINITION, GET_ORDER_DEFINITION, GET_PRODUCT_DEFINITION, LIST_CUSTOMERS_DEFINITION, LIST_ORDERS_DEFINITION, LIST_PRODUCTS_DEFINITION, UPDATE_CUSTOMER_DEFINITION, UPDATE_ORDER_DEFINITION, UPDATE_PRODUCT_DEFINITION
from ..models import CreateCustomerInput, CreateOrderInput, CreateProductInput, Customer, CustomerPage, DeleteCustomerInput, DeleteOrderInput, DeleteProductInput, GetCustomerInput, GetOrderInput, GetProductInput, ListCustomersInput, ListOrdersInput, ListProductsInput, Order, OrderPage, Product, ProductPage, UpdateCustomerInput, UpdateOrderInput, UpdateProductInput

class Connection:

    __slots__ = ('_list_orders', '_get_order', '_create_order', '_update_order', '_list_customers', '_get_customer', '_create_customer', '_update_customer', '_delete_customer', '_list_products', '_get_product', '_create_product', '_update_product', '_delete_product', '_delete_order', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_orders: Query[ListOrdersInput, OrderPage],
        get_order: Query[GetOrderInput, Order],
        create_order: Mutation[CreateOrderInput, Order],
        update_order: Mutation[UpdateOrderInput, Order],
        list_customers: Query[ListCustomersInput, CustomerPage],
        get_customer: Query[GetCustomerInput, Customer],
        create_customer: Mutation[CreateCustomerInput, Customer],
        update_customer: Mutation[UpdateCustomerInput, Customer],
        delete_customer: Mutation[DeleteCustomerInput, Customer],
        list_products: Query[ListProductsInput, ProductPage],
        get_product: Query[GetProductInput, Product],
        create_product: Mutation[CreateProductInput, Product],
        update_product: Mutation[UpdateProductInput, Product],
        delete_product: Mutation[DeleteProductInput, Product],
        delete_order: Mutation[DeleteOrderInput, Order],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_orders is None or get_order is None or create_order is None or update_order is None or list_customers is None or get_customer is None or create_customer is None or update_customer is None or delete_customer is None or list_products is None or get_product is None or create_product is None or update_product is None or delete_product is None or delete_order is None:
            raise ValueError("WooCommerce connection provider and operations are required")
        if list_orders.definition().operation != LIST_ORDERS_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if get_order.definition().operation != GET_ORDER_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if create_order.definition().operation != CREATE_ORDER_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if update_order.definition().operation != UPDATE_ORDER_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if list_customers.definition().operation != LIST_CUSTOMERS_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if get_customer.definition().operation != GET_CUSTOMER_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if create_customer.definition().operation != CREATE_CUSTOMER_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if update_customer.definition().operation != UPDATE_CUSTOMER_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if delete_customer.definition().operation != DELETE_CUSTOMER_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if list_products.definition().operation != LIST_PRODUCTS_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if get_product.definition().operation != GET_PRODUCT_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if create_product.definition().operation != CREATE_PRODUCT_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if update_product.definition().operation != UPDATE_PRODUCT_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if delete_product.definition().operation != DELETE_PRODUCT_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        if delete_order.definition().operation != DELETE_ORDER_DEFINITION.operation:
            raise ValueError("WooCommerce connection operation identity differs")
        self.reference = reference
        self._list_orders = list_orders
        self._get_order = get_order
        self._create_order = create_order
        self._update_order = update_order
        self._list_customers = list_customers
        self._get_customer = get_customer
        self._create_customer = create_customer
        self._update_customer = update_customer
        self._delete_customer = delete_customer
        self._list_products = list_products
        self._get_product = get_product
        self._create_product = create_product
        self._update_product = update_product
        self._delete_product = delete_product
        self._delete_order = delete_order
        self._client = client

    def list_orders(self) -> Query[ListOrdersInput, OrderPage]:
        return self._list_orders

    def get_order(self) -> Query[GetOrderInput, Order]:
        return self._get_order

    def create_order(self) -> Mutation[CreateOrderInput, Order]:
        return self._create_order

    def update_order(self) -> Mutation[UpdateOrderInput, Order]:
        return self._update_order

    def list_customers(self) -> Query[ListCustomersInput, CustomerPage]:
        return self._list_customers

    def get_customer(self) -> Query[GetCustomerInput, Customer]:
        return self._get_customer

    def create_customer(self) -> Mutation[CreateCustomerInput, Customer]:
        return self._create_customer

    def update_customer(self) -> Mutation[UpdateCustomerInput, Customer]:
        return self._update_customer

    def delete_customer(self) -> Mutation[DeleteCustomerInput, Customer]:
        return self._delete_customer

    def list_products(self) -> Query[ListProductsInput, ProductPage]:
        return self._list_products

    def get_product(self) -> Query[GetProductInput, Product]:
        return self._get_product

    def create_product(self) -> Mutation[CreateProductInput, Product]:
        return self._create_product

    def update_product(self) -> Mutation[UpdateProductInput, Product]:
        return self._update_product

    def delete_product(self) -> Mutation[DeleteProductInput, Product]:
        return self._delete_product

    def delete_order(self) -> Mutation[DeleteOrderInput, Order]:
        return self._delete_order

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "woocommerce.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("WooCommerce connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.woocommerce.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("WooCommerce client is required")
    return Connection(reference, client.list_orders(), client.get_order(), client.create_order(), client.update_order(), client.list_customers(), client.get_customer(), client.create_customer(), client.update_customer(), client.delete_customer(), client.list_products(), client.get_product(), client.create_product(), client.update_product(), client.delete_product(), client.delete_order(), client)

setattr(new_connection, '__module__', 'dex_connectors.woocommerce.connection')


def new_connection_with_operations(
    list_orders: Query[ListOrdersInput, OrderPage],
    get_order: Query[GetOrderInput, Order],
    create_order: Mutation[CreateOrderInput, Order],
    update_order: Mutation[UpdateOrderInput, Order],
    list_customers: Query[ListCustomersInput, CustomerPage],
    get_customer: Query[GetCustomerInput, Customer],
    create_customer: Mutation[CreateCustomerInput, Customer],
    update_customer: Mutation[UpdateCustomerInput, Customer],
    delete_customer: Mutation[DeleteCustomerInput, Customer],
    list_products: Query[ListProductsInput, ProductPage],
    get_product: Query[GetProductInput, Product],
    create_product: Mutation[CreateProductInput, Product],
    update_product: Mutation[UpdateProductInput, Product],
    delete_product: Mutation[DeleteProductInput, Product],
    delete_order: Mutation[DeleteOrderInput, Order],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_orders, get_order, create_order, update_order, list_customers, get_customer, create_customer, update_customer, delete_customer, list_products, get_product, create_product, update_product, delete_product, delete_order)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.woocommerce.connection')


class CredentialMaterialError(ValueError):
    "Stored WooCommerce credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("WooCommerce stored credential does not match the connector credential fields")
        if set(material) - set(('consumer_key', 'consumer_secret')):
            raise CredentialMaterialError("WooCommerce stored credential does not match the connector credential fields")
        consumer_key = material.get("consumer_key")
        if consumer_key is not None and not (isinstance(consumer_key, str)):
            raise CredentialMaterialError("WooCommerce credential consumer_key has an invalid type")
        consumer_secret = material.get("consumer_secret")
        if consumer_secret is not None and not (isinstance(consumer_secret, str)):
            raise CredentialMaterialError("WooCommerce credential consumer_secret has an invalid type")
        if not consumer_key:
            raise CredentialMaterialError("WooCommerce credential consumer_key is required")
        if not consumer_secret:
            raise CredentialMaterialError("WooCommerce credential consumer_secret is required")
        return Credentials(SecretString(consumer_key), SecretString(consumer_secret))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("WooCommerce connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("WooCommerce project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("WooCommerce project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.woocommerce.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"storeUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("WooCommerce configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "storeUrl" in value:
        store_url = value["storeUrl"]
        if not (isinstance(store_url, str)):
            raise ValueError("WooCommerce configuration storeUrl has an invalid type")
        config_arguments['store_url'] = store_url
    else:
        raise ValueError("WooCommerce configuration storeUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("WooCommerce configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("WooCommerce configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
