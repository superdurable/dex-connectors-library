# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CustomerIDInput, CustomerPage, DiscountIDInput, DiscountPage, GetTransactionInput, ListCustomersInput, ListDiscountsInput, ListPricesInput, ListProductsInput, ListSubscriptionsInput, ListTransactionsInput, PaddleCustomer, PaddleDiscount, PaddlePrice, PaddleProduct, PaddleSubscription, PriceIDInput, PricePage, ProductIDInput, ProductPage, SubscriptionIDInput, SubscriptionPage, TransactionPage, TransactionStatus
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_CUSTOMER_DEFINITION, GET_DISCOUNT_DEFINITION, GET_PRICE_DEFINITION, GET_PRODUCT_DEFINITION, GET_SUBSCRIPTION_DEFINITION, GET_TRANSACTION_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CUSTOMERS_DEFINITION, LIST_DISCOUNTS_DEFINITION, LIST_PRICES_DEFINITION, LIST_PRODUCTS_DEFINITION, LIST_SUBSCRIPTIONS_DEFINITION, LIST_TRANSACTIONS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def list_customers_listed(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_customers_listed, '__module__', "dex_connectors.paddle.paddlemock")

def list_customers_provider_rejected(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_customers_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def list_customers_invalid_response(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_customers_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def list_customers_defect(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_customers_defect, '__module__', "dex_connectors.paddle.paddlemock")

def list_customers_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerPage]:
    return Case.retry(failure, after_seconds)

setattr(list_customers_retry, '__module__', "dex_connectors.paddle.paddlemock")

def list_customers_listed_default() -> Case[CustomerPage]:
    return Case.branch_result(LISTED, CustomerPage(items=(PaddleCustomer(id='ctm_01hv8wptq8987qeep44cyrewp9', email='customer@example.com', name='Sample Customer', status='active'),), has_more=False, next_cursor=''))

setattr(list_customers_listed_default, '__module__', "dex_connectors.paddle.paddlemock")

def get_customer_found(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_customer_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_customer_not_found(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_customer_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_customer_provider_rejected(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_customer_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def get_customer_invalid_response(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_customer_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def get_customer_defect(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_customer_defect, '__module__', "dex_connectors.paddle.paddlemock")

def get_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleCustomer]:
    return Case.retry(failure, after_seconds)

setattr(get_customer_retry, '__module__', "dex_connectors.paddle.paddlemock")

def get_customer_found_default() -> Case[PaddleCustomer]:
    return Case.branch_result(FOUND, PaddleCustomer(id='ctm_01hv8wptq8987qeep44cyrewp9', email='customer@example.com', name='Sample Customer', status='active'))

setattr(get_customer_found_default, '__module__', "dex_connectors.paddle.paddlemock")

def list_discounts_listed(value: DiscountPage, failure: Failure | None = None) -> Case[DiscountPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_discounts_listed, '__module__', "dex_connectors.paddle.paddlemock")

def list_discounts_provider_rejected(value: DiscountPage, failure: Failure | None = None) -> Case[DiscountPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_discounts_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def list_discounts_invalid_response(value: DiscountPage, failure: Failure | None = None) -> Case[DiscountPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_discounts_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def list_discounts_defect(value: DiscountPage, failure: Failure | None = None) -> Case[DiscountPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_discounts_defect, '__module__', "dex_connectors.paddle.paddlemock")

def list_discounts_retry(failure: Failure, after_seconds: float = 0) -> Case[DiscountPage]:
    return Case.retry(failure, after_seconds)

setattr(list_discounts_retry, '__module__', "dex_connectors.paddle.paddlemock")

def list_discounts_listed_default() -> Case[DiscountPage]:
    return Case.branch_result(LISTED, DiscountPage(items=(PaddleDiscount(id='dsc_01gtgztp8fpchantd5g1wrksa3', code='SAVE10', description='Sample discount', type='percentage', amount='10', status='active'),), has_more=False, next_cursor=''))

setattr(list_discounts_listed_default, '__module__', "dex_connectors.paddle.paddlemock")

def get_discount_found(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_discount_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_discount_not_found(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_discount_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_discount_provider_rejected(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_discount_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def get_discount_invalid_response(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_discount_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def get_discount_defect(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_discount_defect, '__module__', "dex_connectors.paddle.paddlemock")

def get_discount_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleDiscount]:
    return Case.retry(failure, after_seconds)

setattr(get_discount_retry, '__module__', "dex_connectors.paddle.paddlemock")

def get_discount_found_default() -> Case[PaddleDiscount]:
    return Case.branch_result(FOUND, PaddleDiscount(id='dsc_01gtgztp8fpchantd5g1wrksa3', code='SAVE10', description='Sample discount', type='percentage', amount='10', status='active'))

setattr(get_discount_found_default, '__module__', "dex_connectors.paddle.paddlemock")

def list_products_listed(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_products_listed, '__module__', "dex_connectors.paddle.paddlemock")

def list_products_provider_rejected(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_products_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def list_products_invalid_response(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_products_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def list_products_defect(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_products_defect, '__module__', "dex_connectors.paddle.paddlemock")

def list_products_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductPage]:
    return Case.retry(failure, after_seconds)

setattr(list_products_retry, '__module__', "dex_connectors.paddle.paddlemock")

def list_products_listed_default() -> Case[ProductPage]:
    return Case.branch_result(LISTED, ProductPage(items=(PaddleProduct(id='pro_01htz88xpr0mm7b3ta2pjkr7w2', name='Sample Product', tax_category='standard', status='active'),), has_more=False, next_cursor=''))

setattr(list_products_listed_default, '__module__', "dex_connectors.paddle.paddlemock")

def get_product_found(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_product_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_product_not_found(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_product_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_product_provider_rejected(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_product_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def get_product_invalid_response(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_product_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def get_product_defect(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_product_defect, '__module__', "dex_connectors.paddle.paddlemock")

def get_product_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleProduct]:
    return Case.retry(failure, after_seconds)

setattr(get_product_retry, '__module__', "dex_connectors.paddle.paddlemock")

def get_product_found_default() -> Case[PaddleProduct]:
    return Case.branch_result(FOUND, PaddleProduct(id='pro_01htz88xpr0mm7b3ta2pjkr7w2', name='Sample Product', tax_category='standard', status='active'))

setattr(get_product_found_default, '__module__', "dex_connectors.paddle.paddlemock")

def list_prices_listed(value: PricePage, failure: Failure | None = None) -> Case[PricePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_prices_listed, '__module__', "dex_connectors.paddle.paddlemock")

def list_prices_provider_rejected(value: PricePage, failure: Failure | None = None) -> Case[PricePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_prices_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def list_prices_invalid_response(value: PricePage, failure: Failure | None = None) -> Case[PricePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_prices_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def list_prices_defect(value: PricePage, failure: Failure | None = None) -> Case[PricePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_prices_defect, '__module__', "dex_connectors.paddle.paddlemock")

def list_prices_retry(failure: Failure, after_seconds: float = 0) -> Case[PricePage]:
    return Case.retry(failure, after_seconds)

setattr(list_prices_retry, '__module__', "dex_connectors.paddle.paddlemock")

def list_prices_listed_default() -> Case[PricePage]:
    return Case.branch_result(LISTED, PricePage(items=(PaddlePrice(id='pri_01hv0vax6rv18t4tamj848ne4d', product_id='pro_01htz88xpr0mm7b3ta2pjkr7w2', description='Monthly price', amount='500', currency_code='USD', status='active', billing_interval='month', billing_frequency=1),), has_more=False, next_cursor=''))

setattr(list_prices_listed_default, '__module__', "dex_connectors.paddle.paddlemock")

def get_price_found(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_price_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_price_not_found(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_price_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_price_provider_rejected(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_price_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def get_price_invalid_response(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_price_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def get_price_defect(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_price_defect, '__module__', "dex_connectors.paddle.paddlemock")

def get_price_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddlePrice]:
    return Case.retry(failure, after_seconds)

setattr(get_price_retry, '__module__', "dex_connectors.paddle.paddlemock")

def get_price_found_default() -> Case[PaddlePrice]:
    return Case.branch_result(FOUND, PaddlePrice(id='pri_01hv0vax6rv18t4tamj848ne4d', product_id='pro_01htz88xpr0mm7b3ta2pjkr7w2', description='Monthly price', amount='500', currency_code='USD', status='active', billing_interval='month', billing_frequency=1))

setattr(get_price_found_default, '__module__', "dex_connectors.paddle.paddlemock")

def list_transactions_listed(value: TransactionPage, failure: Failure | None = None) -> Case[TransactionPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_transactions_listed, '__module__', "dex_connectors.paddle.paddlemock")

def list_transactions_provider_rejected(value: TransactionPage, failure: Failure | None = None) -> Case[TransactionPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_transactions_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def list_transactions_invalid_response(value: TransactionPage, failure: Failure | None = None) -> Case[TransactionPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_transactions_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def list_transactions_defect(value: TransactionPage, failure: Failure | None = None) -> Case[TransactionPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_transactions_defect, '__module__', "dex_connectors.paddle.paddlemock")

def list_transactions_retry(failure: Failure, after_seconds: float = 0) -> Case[TransactionPage]:
    return Case.retry(failure, after_seconds)

setattr(list_transactions_retry, '__module__', "dex_connectors.paddle.paddlemock")

def list_transactions_listed_default() -> Case[TransactionPage]:
    return Case.branch_result(LISTED, TransactionPage(items=(TransactionStatus(id='txn_01hv8wptq8987qeep44cyrewp9', status='completed', currency_code='USD'),), has_more=False, next_cursor=''))

setattr(list_transactions_listed_default, '__module__', "dex_connectors.paddle.paddlemock")

def list_subscriptions_listed(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_subscriptions_listed, '__module__', "dex_connectors.paddle.paddlemock")

def list_subscriptions_provider_rejected(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subscriptions_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def list_subscriptions_invalid_response(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subscriptions_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def list_subscriptions_defect(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subscriptions_defect, '__module__', "dex_connectors.paddle.paddlemock")

def list_subscriptions_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subscriptions_retry, '__module__', "dex_connectors.paddle.paddlemock")

def list_subscriptions_listed_default() -> Case[SubscriptionPage]:
    return Case.branch_result(LISTED, SubscriptionPage(items=(PaddleSubscription(id='sub_01hv8y5ehszzq0yv20ttx3166y', status='active', next_billed_at='2030-05-12T10:37:59Z'),), has_more=False, next_cursor=''))

setattr(list_subscriptions_listed_default, '__module__', "dex_connectors.paddle.paddlemock")

def get_subscription_found(value: PaddleSubscription, failure: Failure | None = None) -> Case[PaddleSubscription]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_subscription_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_subscription_not_found(value: PaddleSubscription, failure: Failure | None = None) -> Case[PaddleSubscription]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_subscription_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_subscription_provider_rejected(value: PaddleSubscription, failure: Failure | None = None) -> Case[PaddleSubscription]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_subscription_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def get_subscription_invalid_response(value: PaddleSubscription, failure: Failure | None = None) -> Case[PaddleSubscription]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_subscription_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def get_subscription_defect(value: PaddleSubscription, failure: Failure | None = None) -> Case[PaddleSubscription]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_subscription_defect, '__module__', "dex_connectors.paddle.paddlemock")

def get_subscription_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleSubscription]:
    return Case.retry(failure, after_seconds)

setattr(get_subscription_retry, '__module__', "dex_connectors.paddle.paddlemock")

def get_subscription_found_default() -> Case[PaddleSubscription]:
    return Case.branch_result(FOUND, PaddleSubscription(id='sub_01hv8y5ehszzq0yv20ttx3166y', status='active', next_billed_at='2030-05-12T10:37:59Z'))

setattr(get_subscription_found_default, '__module__', "dex_connectors.paddle.paddlemock")

def get_transaction_found(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_transaction_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_transaction_not_found(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_transaction_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def get_transaction_provider_rejected(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_transaction_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def get_transaction_invalid_response(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_transaction_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def get_transaction_defect(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_transaction_defect, '__module__', "dex_connectors.paddle.paddlemock")

def get_transaction_retry(failure: Failure, after_seconds: float = 0) -> Case[TransactionStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_transaction_retry, '__module__', "dex_connectors.paddle.paddlemock")

def get_transaction_found_default() -> Case[TransactionStatus]:
    return Case.branch_result(FOUND, TransactionStatus(id='txn_01hv8wptq8987qeep44cyrewp9', status='completed', currency_code='USD'))

setattr(get_transaction_found_default, '__module__', "dex_connectors.paddle.paddlemock")


class Mock:

    def __init__(self, connection_name: str = "paddle") -> None:
        self.list_customers_script: Query[ListCustomersInput, CustomerPage] = Query(LIST_CUSTOMERS_DEFINITION)
        self.list_customers_script.default(list_customers_listed_default())
        self.get_customer_script: Query[CustomerIDInput, PaddleCustomer] = Query(GET_CUSTOMER_DEFINITION)
        self.get_customer_script.default(get_customer_found_default())
        self.list_discounts_script: Query[ListDiscountsInput, DiscountPage] = Query(LIST_DISCOUNTS_DEFINITION)
        self.list_discounts_script.default(list_discounts_listed_default())
        self.get_discount_script: Query[DiscountIDInput, PaddleDiscount] = Query(GET_DISCOUNT_DEFINITION)
        self.get_discount_script.default(get_discount_found_default())
        self.list_products_script: Query[ListProductsInput, ProductPage] = Query(LIST_PRODUCTS_DEFINITION)
        self.list_products_script.default(list_products_listed_default())
        self.get_product_script: Query[ProductIDInput, PaddleProduct] = Query(GET_PRODUCT_DEFINITION)
        self.get_product_script.default(get_product_found_default())
        self.list_prices_script: Query[ListPricesInput, PricePage] = Query(LIST_PRICES_DEFINITION)
        self.list_prices_script.default(list_prices_listed_default())
        self.get_price_script: Query[PriceIDInput, PaddlePrice] = Query(GET_PRICE_DEFINITION)
        self.get_price_script.default(get_price_found_default())
        self.list_transactions_script: Query[ListTransactionsInput, TransactionPage] = Query(LIST_TRANSACTIONS_DEFINITION)
        self.list_transactions_script.default(list_transactions_listed_default())
        self.list_subscriptions_script: Query[ListSubscriptionsInput, SubscriptionPage] = Query(LIST_SUBSCRIPTIONS_DEFINITION)
        self.list_subscriptions_script.default(list_subscriptions_listed_default())
        self.get_subscription_script: Query[SubscriptionIDInput, PaddleSubscription] = Query(GET_SUBSCRIPTION_DEFINITION)
        self.get_subscription_script.default(get_subscription_found_default())
        self.get_transaction_script: Query[GetTransactionInput, TransactionStatus] = Query(GET_TRANSACTION_DEFINITION)
        self.get_transaction_script.default(get_transaction_found_default())
        self._connection = new_connection_with_operations(
            list_customers=self.list_customers_script,
            get_customer=self.get_customer_script,
            list_discounts=self.list_discounts_script,
            get_discount=self.get_discount_script,
            list_products=self.list_products_script,
            get_product=self.get_product_script,
            list_prices=self.list_prices_script,
            get_price=self.get_price_script,
            list_transactions=self.list_transactions_script,
            list_subscriptions=self.list_subscriptions_script,
            get_subscription=self.get_subscription_script,
            get_transaction=self.get_transaction_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.paddle.paddlemock")

__all__ = [
    "Mock",
    "list_customers_listed",
    "list_customers_provider_rejected",
    "list_customers_invalid_response",
    "list_customers_defect",
    "list_customers_retry",
    "list_customers_listed_default",
    "get_customer_found",
    "get_customer_not_found",
    "get_customer_provider_rejected",
    "get_customer_invalid_response",
    "get_customer_defect",
    "get_customer_retry",
    "get_customer_found_default",
    "list_discounts_listed",
    "list_discounts_provider_rejected",
    "list_discounts_invalid_response",
    "list_discounts_defect",
    "list_discounts_retry",
    "list_discounts_listed_default",
    "get_discount_found",
    "get_discount_not_found",
    "get_discount_provider_rejected",
    "get_discount_invalid_response",
    "get_discount_defect",
    "get_discount_retry",
    "get_discount_found_default",
    "list_products_listed",
    "list_products_provider_rejected",
    "list_products_invalid_response",
    "list_products_defect",
    "list_products_retry",
    "list_products_listed_default",
    "get_product_found",
    "get_product_not_found",
    "get_product_provider_rejected",
    "get_product_invalid_response",
    "get_product_defect",
    "get_product_retry",
    "get_product_found_default",
    "list_prices_listed",
    "list_prices_provider_rejected",
    "list_prices_invalid_response",
    "list_prices_defect",
    "list_prices_retry",
    "list_prices_listed_default",
    "get_price_found",
    "get_price_not_found",
    "get_price_provider_rejected",
    "get_price_invalid_response",
    "get_price_defect",
    "get_price_retry",
    "get_price_found_default",
    "list_transactions_listed",
    "list_transactions_provider_rejected",
    "list_transactions_invalid_response",
    "list_transactions_defect",
    "list_transactions_retry",
    "list_transactions_listed_default",
    "list_subscriptions_listed",
    "list_subscriptions_provider_rejected",
    "list_subscriptions_invalid_response",
    "list_subscriptions_defect",
    "list_subscriptions_retry",
    "list_subscriptions_listed_default",
    "get_subscription_found",
    "get_subscription_not_found",
    "get_subscription_provider_rejected",
    "get_subscription_invalid_response",
    "get_subscription_defect",
    "get_subscription_retry",
    "get_subscription_found_default",
    "get_transaction_found",
    "get_transaction_not_found",
    "get_transaction_provider_rejected",
    "get_transaction_invalid_response",
    "get_transaction_defect",
    "get_transaction_retry",
    "get_transaction_found_default",
]
