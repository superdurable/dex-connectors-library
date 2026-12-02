# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, COUNT_ORDERS_DEFINITION, CREATE_ORDER_DEFINITION, CREATE_PRODUCT_DEFINITION, DELETE_ORDER_DEFINITION, DELETE_PRODUCT_DEFINITION, GET_ORDER_DEFINITION, GET_PRODUCT_DEFINITION, LIST_ORDERS_DEFINITION, LIST_PRODUCTS_DEFINITION, UPDATE_ORDER_DEFINITION, UPDATE_PRODUCT_DEFINITION
from ..models import CountOrdersInput, CreateOrderInput, CreateProductInput, DeleteOrderInput, DeleteProductInput, DeletedOrder, DeletedProduct, GetOrderInput, GetProductInput, ListOrdersInput, ListProductsInput, Order, OrderCount, OrderPage, Product, ProductPage, UpdateOrderInput, UpdateProductInput

class Connection:

    __slots__ = ('_get_order', '_list_orders', '_count_orders', '_create_order', '_update_order', '_delete_order', '_get_product', '_list_products', '_create_product', '_update_product', '_delete_product', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_order: Query[GetOrderInput, Order],
        list_orders: Query[ListOrdersInput, OrderPage],
        count_orders: Query[CountOrdersInput, OrderCount],
        create_order: Mutation[CreateOrderInput, Order],
        update_order: Mutation[UpdateOrderInput, Order],
        delete_order: Mutation[DeleteOrderInput, DeletedOrder],
        get_product: Query[GetProductInput, Product],
        list_products: Query[ListProductsInput, ProductPage],
        create_product: Mutation[CreateProductInput, Product],
        update_product: Mutation[UpdateProductInput, Product],
        delete_product: Mutation[DeleteProductInput, DeletedProduct],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_order is None or list_orders is None or count_orders is None or create_order is None or update_order is None or delete_order is None or get_product is None or list_products is None or create_product is None or update_product is None or delete_product is None:
            raise ValueError("Shopify connection provider and operations are required")
        if get_order.definition().operation != GET_ORDER_DEFINITION.operation:
            raise ValueError("Shopify connection operation identity differs")
        if list_orders.definition().operation != LIST_ORDERS_DEFINITION.operation:
            raise ValueError("Shopify connection operation identity differs")
        if count_orders.definition().operation != COUNT_ORDERS_DEFINITION.operation:
            raise ValueError("Shopify connection operation identity differs")
        if create_order.definition().operation != CREATE_ORDER_DEFINITION.operation:
            raise ValueError("Shopify connection operation identity differs")
        if update_order.definition().operation != UPDATE_ORDER_DEFINITION.operation:
            raise ValueError("Shopify connection operation identity differs")
        if delete_order.definition().operation != DELETE_ORDER_DEFINITION.operation:
            raise ValueError("Shopify connection operation identity differs")
        if get_product.definition().operation != GET_PRODUCT_DEFINITION.operation:
            raise ValueError("Shopify connection operation identity differs")
        if list_products.definition().operation != LIST_PRODUCTS_DEFINITION.operation:
            raise ValueError("Shopify connection operation identity differs")
        if create_product.definition().operation != CREATE_PRODUCT_DEFINITION.operation:
            raise ValueError("Shopify connection operation identity differs")
        if update_product.definition().operation != UPDATE_PRODUCT_DEFINITION.operation:
            raise ValueError("Shopify connection operation identity differs")
        if delete_product.definition().operation != DELETE_PRODUCT_DEFINITION.operation:
            raise ValueError("Shopify connection operation identity differs")
        self.reference = reference
        self._get_order = get_order
        self._list_orders = list_orders
        self._count_orders = count_orders
        self._create_order = create_order
        self._update_order = update_order
        self._delete_order = delete_order
        self._get_product = get_product
        self._list_products = list_products
        self._create_product = create_product
        self._update_product = update_product
        self._delete_product = delete_product
        self._client = client

    def get_order(self) -> Query[GetOrderInput, Order]:
        return self._get_order

    def list_orders(self) -> Query[ListOrdersInput, OrderPage]:
        return self._list_orders

    def count_orders(self) -> Query[CountOrdersInput, OrderCount]:
        return self._count_orders

    def create_order(self) -> Mutation[CreateOrderInput, Order]:
        return self._create_order

    def update_order(self) -> Mutation[UpdateOrderInput, Order]:
        return self._update_order

    def delete_order(self) -> Mutation[DeleteOrderInput, DeletedOrder]:
        return self._delete_order

    def get_product(self) -> Query[GetProductInput, Product]:
        return self._get_product

    def list_products(self) -> Query[ListProductsInput, ProductPage]:
        return self._list_products

    def create_product(self) -> Mutation[CreateProductInput, Product]:
        return self._create_product

    def update_product(self) -> Mutation[UpdateProductInput, Product]:
        return self._update_product

    def delete_product(self) -> Mutation[DeleteProductInput, DeletedProduct]:
        return self._delete_product

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "shopify.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Shopify connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.shopify.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Shopify client is required")
    return Connection(reference, client.get_order(), client.list_orders(), client.count_orders(), client.create_order(), client.update_order(), client.delete_order(), client.get_product(), client.list_products(), client.create_product(), client.update_product(), client.delete_product(), client)

setattr(new_connection, '__module__', 'dex_connectors.shopify.connection')


def new_connection_with_operations(
    get_order: Query[GetOrderInput, Order],
    list_orders: Query[ListOrdersInput, OrderPage],
    count_orders: Query[CountOrdersInput, OrderCount],
    create_order: Mutation[CreateOrderInput, Order],
    update_order: Mutation[UpdateOrderInput, Order],
    delete_order: Mutation[DeleteOrderInput, DeletedOrder],
    get_product: Query[GetProductInput, Product],
    list_products: Query[ListProductsInput, ProductPage],
    create_product: Mutation[CreateProductInput, Product],
    update_product: Mutation[UpdateProductInput, Product],
    delete_product: Mutation[DeleteProductInput, DeletedProduct],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_order, list_orders, count_orders, create_order, update_order, delete_order, get_product, list_products, create_product, update_product, delete_product)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.shopify.connection')


class CredentialMaterialError(ValueError):
    "Stored Shopify credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Shopify stored credential does not match the connector credential fields")
        if set(material) - set(('access_token',)):
            raise CredentialMaterialError("Shopify stored credential does not match the connector credential fields")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("Shopify credential access_token has an invalid type")
        if not access_token:
            raise CredentialMaterialError("Shopify credential access_token is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Shopify connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Shopify project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Shopify project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.shopify.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"shopSubdomain", "timeout", "maxResponseBytes"}:
        raise ValueError("Shopify configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "shopSubdomain" in value:
        shop_subdomain = value["shopSubdomain"]
        if not (isinstance(shop_subdomain, str)):
            raise ValueError("Shopify configuration shopSubdomain has an invalid type")
        config_arguments['shop_subdomain'] = shop_subdomain
    else:
        raise ValueError("Shopify configuration shopSubdomain is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Shopify configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Shopify configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
