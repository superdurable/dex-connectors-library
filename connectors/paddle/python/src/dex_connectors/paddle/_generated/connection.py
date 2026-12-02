# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_CUSTOMER_DEFINITION, GET_DISCOUNT_DEFINITION, GET_PRICE_DEFINITION, GET_PRODUCT_DEFINITION, GET_SUBSCRIPTION_DEFINITION, GET_TRANSACTION_DEFINITION, LIST_CUSTOMERS_DEFINITION, LIST_DISCOUNTS_DEFINITION, LIST_PRICES_DEFINITION, LIST_PRODUCTS_DEFINITION, LIST_SUBSCRIPTIONS_DEFINITION, LIST_TRANSACTIONS_DEFINITION
from ..models import CustomerIDInput, CustomerPage, DiscountIDInput, DiscountPage, GetTransactionInput, ListCustomersInput, ListDiscountsInput, ListPricesInput, ListProductsInput, ListSubscriptionsInput, ListTransactionsInput, PaddleCustomer, PaddleDiscount, PaddlePrice, PaddleProduct, PaddleSubscription, PriceIDInput, PricePage, ProductIDInput, ProductPage, SubscriptionIDInput, SubscriptionPage, TransactionPage, TransactionStatus

class Connection:

    __slots__ = ('_list_customers', '_get_customer', '_list_discounts', '_get_discount', '_list_products', '_get_product', '_list_prices', '_get_price', '_list_transactions', '_list_subscriptions', '_get_subscription', '_get_transaction', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_customers: Query[ListCustomersInput, CustomerPage],
        get_customer: Query[CustomerIDInput, PaddleCustomer],
        list_discounts: Query[ListDiscountsInput, DiscountPage],
        get_discount: Query[DiscountIDInput, PaddleDiscount],
        list_products: Query[ListProductsInput, ProductPage],
        get_product: Query[ProductIDInput, PaddleProduct],
        list_prices: Query[ListPricesInput, PricePage],
        get_price: Query[PriceIDInput, PaddlePrice],
        list_transactions: Query[ListTransactionsInput, TransactionPage],
        list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage],
        get_subscription: Query[SubscriptionIDInput, PaddleSubscription],
        get_transaction: Query[GetTransactionInput, TransactionStatus],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_customers is None or get_customer is None or list_discounts is None or get_discount is None or list_products is None or get_product is None or list_prices is None or get_price is None or list_transactions is None or list_subscriptions is None or get_subscription is None or get_transaction is None:
            raise ValueError("Paddle connection provider and operations are required")
        if list_customers.definition().operation != LIST_CUSTOMERS_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_customer.definition().operation != GET_CUSTOMER_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if list_discounts.definition().operation != LIST_DISCOUNTS_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_discount.definition().operation != GET_DISCOUNT_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if list_products.definition().operation != LIST_PRODUCTS_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_product.definition().operation != GET_PRODUCT_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if list_prices.definition().operation != LIST_PRICES_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_price.definition().operation != GET_PRICE_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if list_transactions.definition().operation != LIST_TRANSACTIONS_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if list_subscriptions.definition().operation != LIST_SUBSCRIPTIONS_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_subscription.definition().operation != GET_SUBSCRIPTION_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_transaction.definition().operation != GET_TRANSACTION_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        self.reference = reference
        self._list_customers = list_customers
        self._get_customer = get_customer
        self._list_discounts = list_discounts
        self._get_discount = get_discount
        self._list_products = list_products
        self._get_product = get_product
        self._list_prices = list_prices
        self._get_price = get_price
        self._list_transactions = list_transactions
        self._list_subscriptions = list_subscriptions
        self._get_subscription = get_subscription
        self._get_transaction = get_transaction
        self._client = client

    def list_customers(self) -> Query[ListCustomersInput, CustomerPage]:
        return self._list_customers

    def get_customer(self) -> Query[CustomerIDInput, PaddleCustomer]:
        return self._get_customer

    def list_discounts(self) -> Query[ListDiscountsInput, DiscountPage]:
        return self._list_discounts

    def get_discount(self) -> Query[DiscountIDInput, PaddleDiscount]:
        return self._get_discount

    def list_products(self) -> Query[ListProductsInput, ProductPage]:
        return self._list_products

    def get_product(self) -> Query[ProductIDInput, PaddleProduct]:
        return self._get_product

    def list_prices(self) -> Query[ListPricesInput, PricePage]:
        return self._list_prices

    def get_price(self) -> Query[PriceIDInput, PaddlePrice]:
        return self._get_price

    def list_transactions(self) -> Query[ListTransactionsInput, TransactionPage]:
        return self._list_transactions

    def list_subscriptions(self) -> Query[ListSubscriptionsInput, SubscriptionPage]:
        return self._list_subscriptions

    def get_subscription(self) -> Query[SubscriptionIDInput, PaddleSubscription]:
        return self._get_subscription

    def get_transaction(self) -> Query[GetTransactionInput, TransactionStatus]:
        return self._get_transaction

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "paddle.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Paddle connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.paddle.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Paddle client is required")
    return Connection(reference, client.list_customers(), client.get_customer(), client.list_discounts(), client.get_discount(), client.list_products(), client.get_product(), client.list_prices(), client.get_price(), client.list_transactions(), client.list_subscriptions(), client.get_subscription(), client.get_transaction(), client)

setattr(new_connection, '__module__', 'dex_connectors.paddle.connection')


def new_connection_with_operations(
    list_customers: Query[ListCustomersInput, CustomerPage],
    get_customer: Query[CustomerIDInput, PaddleCustomer],
    list_discounts: Query[ListDiscountsInput, DiscountPage],
    get_discount: Query[DiscountIDInput, PaddleDiscount],
    list_products: Query[ListProductsInput, ProductPage],
    get_product: Query[ProductIDInput, PaddleProduct],
    list_prices: Query[ListPricesInput, PricePage],
    get_price: Query[PriceIDInput, PaddlePrice],
    list_transactions: Query[ListTransactionsInput, TransactionPage],
    list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage],
    get_subscription: Query[SubscriptionIDInput, PaddleSubscription],
    get_transaction: Query[GetTransactionInput, TransactionStatus],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_customers, get_customer, list_discounts, get_discount, list_products, get_product, list_prices, get_price, list_transactions, list_subscriptions, get_subscription, get_transaction)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.paddle.connection')


class CredentialMaterialError(ValueError):
    "Stored Paddle credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Paddle stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Paddle stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Paddle credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Paddle credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Paddle connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Paddle project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Paddle project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.paddle.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Paddle configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Paddle configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Paddle configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Paddle configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
