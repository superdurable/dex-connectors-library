# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ARCHIVE_CUSTOMER_DEFINITION, ARCHIVE_DISCOUNT_DEFINITION, ARCHIVE_PRICE_DEFINITION, ARCHIVE_PRODUCT_DEFINITION, CANCEL_TRANSACTION_DEFINITION, CREATE_CUSTOMER_DEFINITION, CREATE_DISCOUNT_DEFINITION, CREATE_PRICE_DEFINITION, CREATE_PRODUCT_DEFINITION, CREATE_TRANSACTION_DEFINITION, GET_CUSTOMER_DEFINITION, GET_DISCOUNT_DEFINITION, GET_PRICE_DEFINITION, GET_PRODUCT_DEFINITION, GET_SUBSCRIPTION_DEFINITION, GET_TRANSACTION_DEFINITION, LIST_CUSTOMERS_DEFINITION, LIST_DISCOUNTS_DEFINITION, LIST_PRICES_DEFINITION, LIST_PRODUCTS_DEFINITION, LIST_SUBSCRIPTIONS_DEFINITION, LIST_TRANSACTIONS_DEFINITION, SET_NEXT_BILLING_DATE_DEFINITION, UPDATE_CUSTOMER_DEFINITION, UPDATE_DISCOUNT_DEFINITION, UPDATE_PRICE_DEFINITION, UPDATE_PRODUCT_DEFINITION, UPDATE_TRANSACTION_DEFINITION
from ..models import CreateCustomerInput, CreateDiscountInput, CreatePriceInput, CreateProductInput, CreateTransactionInput, CustomerIDInput, CustomerPage, DiscountIDInput, DiscountPage, GetTransactionInput, ListCustomersInput, ListDiscountsInput, ListPricesInput, ListProductsInput, ListSubscriptionsInput, ListTransactionsInput, PaddleCustomer, PaddleDiscount, PaddlePrice, PaddleProduct, PaddleSubscription, PriceIDInput, PricePage, ProductIDInput, ProductPage, SetNextBillingDateInput, SubscriptionIDInput, SubscriptionPage, TransactionPage, TransactionStatus, UpdateCustomerInput, UpdateDiscountInput, UpdatePriceInput, UpdateProductInput, UpdateTransactionInput

class Connection:

    __slots__ = ('_list_customers', '_get_customer', '_create_customer', '_update_customer', '_archive_customer', '_list_discounts', '_get_discount', '_create_discount', '_update_discount', '_archive_discount', '_list_products', '_get_product', '_create_product', '_update_product', '_archive_product', '_list_prices', '_get_price', '_create_price', '_update_price', '_archive_price', '_list_transactions', '_create_transaction', '_update_transaction', '_cancel_transaction', '_list_subscriptions', '_get_subscription', '_set_next_billing_date', '_get_transaction', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_customers: Query[ListCustomersInput, CustomerPage],
        get_customer: Query[CustomerIDInput, PaddleCustomer],
        create_customer: Mutation[CreateCustomerInput, PaddleCustomer],
        update_customer: Mutation[UpdateCustomerInput, PaddleCustomer],
        archive_customer: Mutation[CustomerIDInput, PaddleCustomer],
        list_discounts: Query[ListDiscountsInput, DiscountPage],
        get_discount: Query[DiscountIDInput, PaddleDiscount],
        create_discount: Mutation[CreateDiscountInput, PaddleDiscount],
        update_discount: Mutation[UpdateDiscountInput, PaddleDiscount],
        archive_discount: Mutation[DiscountIDInput, PaddleDiscount],
        list_products: Query[ListProductsInput, ProductPage],
        get_product: Query[ProductIDInput, PaddleProduct],
        create_product: Mutation[CreateProductInput, PaddleProduct],
        update_product: Mutation[UpdateProductInput, PaddleProduct],
        archive_product: Mutation[ProductIDInput, PaddleProduct],
        list_prices: Query[ListPricesInput, PricePage],
        get_price: Query[PriceIDInput, PaddlePrice],
        create_price: Mutation[CreatePriceInput, PaddlePrice],
        update_price: Mutation[UpdatePriceInput, PaddlePrice],
        archive_price: Mutation[PriceIDInput, PaddlePrice],
        list_transactions: Query[ListTransactionsInput, TransactionPage],
        create_transaction: Mutation[CreateTransactionInput, TransactionStatus],
        update_transaction: Mutation[UpdateTransactionInput, TransactionStatus],
        cancel_transaction: Mutation[GetTransactionInput, TransactionStatus],
        list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage],
        get_subscription: Query[SubscriptionIDInput, PaddleSubscription],
        set_next_billing_date: Mutation[SetNextBillingDateInput, PaddleSubscription],
        get_transaction: Query[GetTransactionInput, TransactionStatus],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_customers is None or get_customer is None or create_customer is None or update_customer is None or archive_customer is None or list_discounts is None or get_discount is None or create_discount is None or update_discount is None or archive_discount is None or list_products is None or get_product is None or create_product is None or update_product is None or archive_product is None or list_prices is None or get_price is None or create_price is None or update_price is None or archive_price is None or list_transactions is None or create_transaction is None or update_transaction is None or cancel_transaction is None or list_subscriptions is None or get_subscription is None or set_next_billing_date is None or get_transaction is None:
            raise ValueError("Paddle connection provider and operations are required")
        if list_customers.definition().operation != LIST_CUSTOMERS_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_customer.definition().operation != GET_CUSTOMER_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if create_customer.definition().operation != CREATE_CUSTOMER_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if update_customer.definition().operation != UPDATE_CUSTOMER_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if archive_customer.definition().operation != ARCHIVE_CUSTOMER_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if list_discounts.definition().operation != LIST_DISCOUNTS_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_discount.definition().operation != GET_DISCOUNT_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if create_discount.definition().operation != CREATE_DISCOUNT_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if update_discount.definition().operation != UPDATE_DISCOUNT_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if archive_discount.definition().operation != ARCHIVE_DISCOUNT_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if list_products.definition().operation != LIST_PRODUCTS_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_product.definition().operation != GET_PRODUCT_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if create_product.definition().operation != CREATE_PRODUCT_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if update_product.definition().operation != UPDATE_PRODUCT_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if archive_product.definition().operation != ARCHIVE_PRODUCT_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if list_prices.definition().operation != LIST_PRICES_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_price.definition().operation != GET_PRICE_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if create_price.definition().operation != CREATE_PRICE_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if update_price.definition().operation != UPDATE_PRICE_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if archive_price.definition().operation != ARCHIVE_PRICE_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if list_transactions.definition().operation != LIST_TRANSACTIONS_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if create_transaction.definition().operation != CREATE_TRANSACTION_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if update_transaction.definition().operation != UPDATE_TRANSACTION_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if cancel_transaction.definition().operation != CANCEL_TRANSACTION_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if list_subscriptions.definition().operation != LIST_SUBSCRIPTIONS_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_subscription.definition().operation != GET_SUBSCRIPTION_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if set_next_billing_date.definition().operation != SET_NEXT_BILLING_DATE_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        if get_transaction.definition().operation != GET_TRANSACTION_DEFINITION.operation:
            raise ValueError("Paddle connection operation identity differs")
        self.reference = reference
        self._list_customers = list_customers
        self._get_customer = get_customer
        self._create_customer = create_customer
        self._update_customer = update_customer
        self._archive_customer = archive_customer
        self._list_discounts = list_discounts
        self._get_discount = get_discount
        self._create_discount = create_discount
        self._update_discount = update_discount
        self._archive_discount = archive_discount
        self._list_products = list_products
        self._get_product = get_product
        self._create_product = create_product
        self._update_product = update_product
        self._archive_product = archive_product
        self._list_prices = list_prices
        self._get_price = get_price
        self._create_price = create_price
        self._update_price = update_price
        self._archive_price = archive_price
        self._list_transactions = list_transactions
        self._create_transaction = create_transaction
        self._update_transaction = update_transaction
        self._cancel_transaction = cancel_transaction
        self._list_subscriptions = list_subscriptions
        self._get_subscription = get_subscription
        self._set_next_billing_date = set_next_billing_date
        self._get_transaction = get_transaction
        self._client = client

    def list_customers(self) -> Query[ListCustomersInput, CustomerPage]:
        return self._list_customers

    def get_customer(self) -> Query[CustomerIDInput, PaddleCustomer]:
        return self._get_customer

    def create_customer(self) -> Mutation[CreateCustomerInput, PaddleCustomer]:
        return self._create_customer

    def update_customer(self) -> Mutation[UpdateCustomerInput, PaddleCustomer]:
        return self._update_customer

    def archive_customer(self) -> Mutation[CustomerIDInput, PaddleCustomer]:
        return self._archive_customer

    def list_discounts(self) -> Query[ListDiscountsInput, DiscountPage]:
        return self._list_discounts

    def get_discount(self) -> Query[DiscountIDInput, PaddleDiscount]:
        return self._get_discount

    def create_discount(self) -> Mutation[CreateDiscountInput, PaddleDiscount]:
        return self._create_discount

    def update_discount(self) -> Mutation[UpdateDiscountInput, PaddleDiscount]:
        return self._update_discount

    def archive_discount(self) -> Mutation[DiscountIDInput, PaddleDiscount]:
        return self._archive_discount

    def list_products(self) -> Query[ListProductsInput, ProductPage]:
        return self._list_products

    def get_product(self) -> Query[ProductIDInput, PaddleProduct]:
        return self._get_product

    def create_product(self) -> Mutation[CreateProductInput, PaddleProduct]:
        return self._create_product

    def update_product(self) -> Mutation[UpdateProductInput, PaddleProduct]:
        return self._update_product

    def archive_product(self) -> Mutation[ProductIDInput, PaddleProduct]:
        return self._archive_product

    def list_prices(self) -> Query[ListPricesInput, PricePage]:
        return self._list_prices

    def get_price(self) -> Query[PriceIDInput, PaddlePrice]:
        return self._get_price

    def create_price(self) -> Mutation[CreatePriceInput, PaddlePrice]:
        return self._create_price

    def update_price(self) -> Mutation[UpdatePriceInput, PaddlePrice]:
        return self._update_price

    def archive_price(self) -> Mutation[PriceIDInput, PaddlePrice]:
        return self._archive_price

    def list_transactions(self) -> Query[ListTransactionsInput, TransactionPage]:
        return self._list_transactions

    def create_transaction(self) -> Mutation[CreateTransactionInput, TransactionStatus]:
        return self._create_transaction

    def update_transaction(self) -> Mutation[UpdateTransactionInput, TransactionStatus]:
        return self._update_transaction

    def cancel_transaction(self) -> Mutation[GetTransactionInput, TransactionStatus]:
        return self._cancel_transaction

    def list_subscriptions(self) -> Query[ListSubscriptionsInput, SubscriptionPage]:
        return self._list_subscriptions

    def get_subscription(self) -> Query[SubscriptionIDInput, PaddleSubscription]:
        return self._get_subscription

    def set_next_billing_date(self) -> Mutation[SetNextBillingDateInput, PaddleSubscription]:
        return self._set_next_billing_date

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
    return Connection(reference, client.list_customers(), client.get_customer(), client.create_customer(), client.update_customer(), client.archive_customer(), client.list_discounts(), client.get_discount(), client.create_discount(), client.update_discount(), client.archive_discount(), client.list_products(), client.get_product(), client.create_product(), client.update_product(), client.archive_product(), client.list_prices(), client.get_price(), client.create_price(), client.update_price(), client.archive_price(), client.list_transactions(), client.create_transaction(), client.update_transaction(), client.cancel_transaction(), client.list_subscriptions(), client.get_subscription(), client.set_next_billing_date(), client.get_transaction(), client)

setattr(new_connection, '__module__', 'dex_connectors.paddle.connection')


def new_connection_with_operations(
    list_customers: Query[ListCustomersInput, CustomerPage],
    get_customer: Query[CustomerIDInput, PaddleCustomer],
    create_customer: Mutation[CreateCustomerInput, PaddleCustomer],
    update_customer: Mutation[UpdateCustomerInput, PaddleCustomer],
    archive_customer: Mutation[CustomerIDInput, PaddleCustomer],
    list_discounts: Query[ListDiscountsInput, DiscountPage],
    get_discount: Query[DiscountIDInput, PaddleDiscount],
    create_discount: Mutation[CreateDiscountInput, PaddleDiscount],
    update_discount: Mutation[UpdateDiscountInput, PaddleDiscount],
    archive_discount: Mutation[DiscountIDInput, PaddleDiscount],
    list_products: Query[ListProductsInput, ProductPage],
    get_product: Query[ProductIDInput, PaddleProduct],
    create_product: Mutation[CreateProductInput, PaddleProduct],
    update_product: Mutation[UpdateProductInput, PaddleProduct],
    archive_product: Mutation[ProductIDInput, PaddleProduct],
    list_prices: Query[ListPricesInput, PricePage],
    get_price: Query[PriceIDInput, PaddlePrice],
    create_price: Mutation[CreatePriceInput, PaddlePrice],
    update_price: Mutation[UpdatePriceInput, PaddlePrice],
    archive_price: Mutation[PriceIDInput, PaddlePrice],
    list_transactions: Query[ListTransactionsInput, TransactionPage],
    create_transaction: Mutation[CreateTransactionInput, TransactionStatus],
    update_transaction: Mutation[UpdateTransactionInput, TransactionStatus],
    cancel_transaction: Mutation[GetTransactionInput, TransactionStatus],
    list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage],
    get_subscription: Query[SubscriptionIDInput, PaddleSubscription],
    set_next_billing_date: Mutation[SetNextBillingDateInput, PaddleSubscription],
    get_transaction: Query[GetTransactionInput, TransactionStatus],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_customers, get_customer, create_customer, update_customer, archive_customer, list_discounts, get_discount, create_discount, update_discount, archive_discount, list_products, get_product, create_product, update_product, archive_product, list_prices, get_price, create_price, update_price, archive_price, list_transactions, create_transaction, update_transaction, cancel_transaction, list_subscriptions, get_subscription, set_next_billing_date, get_transaction)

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
