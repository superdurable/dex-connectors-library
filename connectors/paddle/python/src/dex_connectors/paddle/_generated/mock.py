# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateCustomerInput, CreateDiscountInput, CreatePriceInput, CreateProductInput, CreateTransactionInput, CustomerIDInput, CustomerPage, DiscountIDInput, DiscountPage, GetTransactionInput, ListCustomersInput, ListDiscountsInput, ListPricesInput, ListProductsInput, ListSubscriptionsInput, ListTransactionsInput, PaddleCustomer, PaddleDiscount, PaddlePrice, PaddleProduct, PaddleSubscription, PriceBillingCycle, PriceIDInput, PricePage, ProductIDInput, ProductPage, SetNextBillingDateInput, SubscriptionIDInput, SubscriptionPage, TransactionPage, TransactionStatus, UpdateCustomerInput, UpdateDiscountInput, UpdatePriceInput, UpdateProductInput, UpdateTransactionInput
from .definitions import CONNECTOR_ID, ARCHIVED, ARCHIVE_CUSTOMER_DEFINITION, ARCHIVE_DISCOUNT_DEFINITION, ARCHIVE_PRICE_DEFINITION, ARCHIVE_PRODUCT_DEFINITION, CANCELED, CANCEL_TRANSACTION_DEFINITION, CREATED, CREATE_CUSTOMER_DEFINITION, CREATE_DISCOUNT_DEFINITION, CREATE_PRICE_DEFINITION, CREATE_PRODUCT_DEFINITION, CREATE_TRANSACTION_DEFINITION, DEFECT, FOUND, GET_CUSTOMER_DEFINITION, GET_DISCOUNT_DEFINITION, GET_PRICE_DEFINITION, GET_PRODUCT_DEFINITION, GET_SUBSCRIPTION_DEFINITION, GET_TRANSACTION_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CUSTOMERS_DEFINITION, LIST_DISCOUNTS_DEFINITION, LIST_PRICES_DEFINITION, LIST_PRODUCTS_DEFINITION, LIST_SUBSCRIPTIONS_DEFINITION, LIST_TRANSACTIONS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SET_NEXT_BILLING_DATE_DEFINITION, UNCERTAIN, UPDATED, UPDATE_CUSTOMER_DEFINITION, UPDATE_DISCOUNT_DEFINITION, UPDATE_PRICE_DEFINITION, UPDATE_PRODUCT_DEFINITION, UPDATE_TRANSACTION_DEFINITION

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

def create_customer_created(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_customer_created, '__module__', "dex_connectors.paddle.paddlemock")

def create_customer_uncertain(value: PaddleCustomer, failure: Failure) -> Case[PaddleCustomer]:
    return Case.uncertain(value, failure)

setattr(create_customer_uncertain, '__module__', "dex_connectors.paddle.paddlemock")

def create_customer_provider_rejected(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_customer_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def create_customer_defect(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_customer_defect, '__module__', "dex_connectors.paddle.paddlemock")

def create_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleCustomer]:
    return Case.retry(failure, after_seconds)

setattr(create_customer_retry, '__module__', "dex_connectors.paddle.paddlemock")

def create_customer_created_default() -> Case[PaddleCustomer]:
    return Case.branch_result(CREATED, PaddleCustomer(id='ctm_01hv8wptq8987qeep44cyrewp9', email='customer@example.com', name='Sample Customer', status='active'))

setattr(create_customer_created_default, '__module__', "dex_connectors.paddle.paddlemock")

def update_customer_updated(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_customer_updated, '__module__', "dex_connectors.paddle.paddlemock")

def update_customer_not_found(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_customer_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def update_customer_provider_rejected(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_customer_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def update_customer_invalid_response(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_customer_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def update_customer_defect(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_customer_defect, '__module__', "dex_connectors.paddle.paddlemock")

def update_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleCustomer]:
    return Case.retry(failure, after_seconds)

setattr(update_customer_retry, '__module__', "dex_connectors.paddle.paddlemock")

def update_customer_updated_default() -> Case[PaddleCustomer]:
    return Case.branch_result(UPDATED, PaddleCustomer(id='ctm_01hv8wptq8987qeep44cyrewp9', email='customer@example.com', name='Sample Customer', status='active'))

setattr(update_customer_updated_default, '__module__', "dex_connectors.paddle.paddlemock")

def archive_customer_archived(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(ARCHIVED, value, failure)

setattr(archive_customer_archived, '__module__', "dex_connectors.paddle.paddlemock")

def archive_customer_not_found(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(archive_customer_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def archive_customer_provider_rejected(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(archive_customer_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def archive_customer_invalid_response(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(archive_customer_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def archive_customer_defect(value: PaddleCustomer, failure: Failure | None = None) -> Case[PaddleCustomer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(archive_customer_defect, '__module__', "dex_connectors.paddle.paddlemock")

def archive_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleCustomer]:
    return Case.retry(failure, after_seconds)

setattr(archive_customer_retry, '__module__', "dex_connectors.paddle.paddlemock")

def archive_customer_archived_default() -> Case[PaddleCustomer]:
    return Case.branch_result(ARCHIVED, PaddleCustomer(id='ctm_01hv8wptq8987qeep44cyrewp9', email='customer@example.com', name='Sample Customer', status='archived'))

setattr(archive_customer_archived_default, '__module__', "dex_connectors.paddle.paddlemock")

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

def create_discount_created(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_discount_created, '__module__', "dex_connectors.paddle.paddlemock")

def create_discount_uncertain(value: PaddleDiscount, failure: Failure) -> Case[PaddleDiscount]:
    return Case.uncertain(value, failure)

setattr(create_discount_uncertain, '__module__', "dex_connectors.paddle.paddlemock")

def create_discount_provider_rejected(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_discount_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def create_discount_defect(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_discount_defect, '__module__', "dex_connectors.paddle.paddlemock")

def create_discount_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleDiscount]:
    return Case.retry(failure, after_seconds)

setattr(create_discount_retry, '__module__', "dex_connectors.paddle.paddlemock")

def create_discount_created_default() -> Case[PaddleDiscount]:
    return Case.branch_result(CREATED, PaddleDiscount(id='dsc_01gtgztp8fpchantd5g1wrksa3', code='SAVE10', description='Sample discount', type='percentage', amount='10', status='active'))

setattr(create_discount_created_default, '__module__', "dex_connectors.paddle.paddlemock")

def update_discount_updated(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_discount_updated, '__module__', "dex_connectors.paddle.paddlemock")

def update_discount_not_found(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_discount_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def update_discount_provider_rejected(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_discount_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def update_discount_invalid_response(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_discount_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def update_discount_defect(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_discount_defect, '__module__', "dex_connectors.paddle.paddlemock")

def update_discount_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleDiscount]:
    return Case.retry(failure, after_seconds)

setattr(update_discount_retry, '__module__', "dex_connectors.paddle.paddlemock")

def update_discount_updated_default() -> Case[PaddleDiscount]:
    return Case.branch_result(UPDATED, PaddleDiscount(id='dsc_01gtgztp8fpchantd5g1wrksa3', code='SAVE10', description='Sample discount', type='percentage', amount='10', status='active'))

setattr(update_discount_updated_default, '__module__', "dex_connectors.paddle.paddlemock")

def archive_discount_archived(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(ARCHIVED, value, failure)

setattr(archive_discount_archived, '__module__', "dex_connectors.paddle.paddlemock")

def archive_discount_not_found(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(archive_discount_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def archive_discount_provider_rejected(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(archive_discount_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def archive_discount_invalid_response(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(archive_discount_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def archive_discount_defect(value: PaddleDiscount, failure: Failure | None = None) -> Case[PaddleDiscount]:
    return Case.branch_result(DEFECT, value, failure)

setattr(archive_discount_defect, '__module__', "dex_connectors.paddle.paddlemock")

def archive_discount_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleDiscount]:
    return Case.retry(failure, after_seconds)

setattr(archive_discount_retry, '__module__', "dex_connectors.paddle.paddlemock")

def archive_discount_archived_default() -> Case[PaddleDiscount]:
    return Case.branch_result(ARCHIVED, PaddleDiscount(id='dsc_01gtgztp8fpchantd5g1wrksa3', code='SAVE10', description='Sample discount', type='percentage', amount='10', status='archived'))

setattr(archive_discount_archived_default, '__module__', "dex_connectors.paddle.paddlemock")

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

def create_product_created(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_product_created, '__module__', "dex_connectors.paddle.paddlemock")

def create_product_uncertain(value: PaddleProduct, failure: Failure) -> Case[PaddleProduct]:
    return Case.uncertain(value, failure)

setattr(create_product_uncertain, '__module__', "dex_connectors.paddle.paddlemock")

def create_product_provider_rejected(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_product_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def create_product_defect(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_product_defect, '__module__', "dex_connectors.paddle.paddlemock")

def create_product_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleProduct]:
    return Case.retry(failure, after_seconds)

setattr(create_product_retry, '__module__', "dex_connectors.paddle.paddlemock")

def create_product_created_default() -> Case[PaddleProduct]:
    return Case.branch_result(CREATED, PaddleProduct(id='pro_01htz88xpr0mm7b3ta2pjkr7w2', name='Sample Product', tax_category='standard', status='active'))

setattr(create_product_created_default, '__module__', "dex_connectors.paddle.paddlemock")

def update_product_updated(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_product_updated, '__module__', "dex_connectors.paddle.paddlemock")

def update_product_not_found(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_product_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def update_product_provider_rejected(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_product_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def update_product_invalid_response(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_product_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def update_product_defect(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_product_defect, '__module__', "dex_connectors.paddle.paddlemock")

def update_product_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleProduct]:
    return Case.retry(failure, after_seconds)

setattr(update_product_retry, '__module__', "dex_connectors.paddle.paddlemock")

def update_product_updated_default() -> Case[PaddleProduct]:
    return Case.branch_result(UPDATED, PaddleProduct(id='pro_01htz88xpr0mm7b3ta2pjkr7w2', name='Sample Product', tax_category='standard', status='active'))

setattr(update_product_updated_default, '__module__', "dex_connectors.paddle.paddlemock")

def archive_product_archived(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(ARCHIVED, value, failure)

setattr(archive_product_archived, '__module__', "dex_connectors.paddle.paddlemock")

def archive_product_not_found(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(archive_product_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def archive_product_provider_rejected(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(archive_product_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def archive_product_invalid_response(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(archive_product_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def archive_product_defect(value: PaddleProduct, failure: Failure | None = None) -> Case[PaddleProduct]:
    return Case.branch_result(DEFECT, value, failure)

setattr(archive_product_defect, '__module__', "dex_connectors.paddle.paddlemock")

def archive_product_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleProduct]:
    return Case.retry(failure, after_seconds)

setattr(archive_product_retry, '__module__', "dex_connectors.paddle.paddlemock")

def archive_product_archived_default() -> Case[PaddleProduct]:
    return Case.branch_result(ARCHIVED, PaddleProduct(id='pro_01htz88xpr0mm7b3ta2pjkr7w2', name='Sample Product', tax_category='standard', status='archived'))

setattr(archive_product_archived_default, '__module__', "dex_connectors.paddle.paddlemock")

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

def create_price_created(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_price_created, '__module__', "dex_connectors.paddle.paddlemock")

def create_price_uncertain(value: PaddlePrice, failure: Failure) -> Case[PaddlePrice]:
    return Case.uncertain(value, failure)

setattr(create_price_uncertain, '__module__', "dex_connectors.paddle.paddlemock")

def create_price_provider_rejected(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_price_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def create_price_defect(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_price_defect, '__module__', "dex_connectors.paddle.paddlemock")

def create_price_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddlePrice]:
    return Case.retry(failure, after_seconds)

setattr(create_price_retry, '__module__', "dex_connectors.paddle.paddlemock")

def create_price_created_default() -> Case[PaddlePrice]:
    return Case.branch_result(CREATED, PaddlePrice(id='pri_01hv0vax6rv18t4tamj848ne4d', product_id='pro_01htz88xpr0mm7b3ta2pjkr7w2', description='Monthly price', amount='500', currency_code='USD', status='active', billing_interval='month', billing_frequency=1))

setattr(create_price_created_default, '__module__', "dex_connectors.paddle.paddlemock")

def update_price_updated(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_price_updated, '__module__', "dex_connectors.paddle.paddlemock")

def update_price_not_found(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_price_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def update_price_provider_rejected(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_price_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def update_price_invalid_response(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_price_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def update_price_defect(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_price_defect, '__module__', "dex_connectors.paddle.paddlemock")

def update_price_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddlePrice]:
    return Case.retry(failure, after_seconds)

setattr(update_price_retry, '__module__', "dex_connectors.paddle.paddlemock")

def update_price_updated_default() -> Case[PaddlePrice]:
    return Case.branch_result(UPDATED, PaddlePrice(id='pri_01hv0vax6rv18t4tamj848ne4d', product_id='pro_01htz88xpr0mm7b3ta2pjkr7w2', description='Monthly price', amount='500', currency_code='USD', status='active', billing_interval='month', billing_frequency=1))

setattr(update_price_updated_default, '__module__', "dex_connectors.paddle.paddlemock")

def archive_price_archived(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(ARCHIVED, value, failure)

setattr(archive_price_archived, '__module__', "dex_connectors.paddle.paddlemock")

def archive_price_not_found(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(archive_price_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def archive_price_provider_rejected(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(archive_price_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def archive_price_invalid_response(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(archive_price_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def archive_price_defect(value: PaddlePrice, failure: Failure | None = None) -> Case[PaddlePrice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(archive_price_defect, '__module__', "dex_connectors.paddle.paddlemock")

def archive_price_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddlePrice]:
    return Case.retry(failure, after_seconds)

setattr(archive_price_retry, '__module__', "dex_connectors.paddle.paddlemock")

def archive_price_archived_default() -> Case[PaddlePrice]:
    return Case.branch_result(ARCHIVED, PaddlePrice(id='pri_01hv0vax6rv18t4tamj848ne4d', product_id='pro_01htz88xpr0mm7b3ta2pjkr7w2', description='Monthly price', amount='500', currency_code='USD', status='archived', billing_interval='month', billing_frequency=1))

setattr(archive_price_archived_default, '__module__', "dex_connectors.paddle.paddlemock")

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

def create_transaction_created(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_transaction_created, '__module__', "dex_connectors.paddle.paddlemock")

def create_transaction_uncertain(value: TransactionStatus, failure: Failure) -> Case[TransactionStatus]:
    return Case.uncertain(value, failure)

setattr(create_transaction_uncertain, '__module__', "dex_connectors.paddle.paddlemock")

def create_transaction_provider_rejected(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_transaction_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def create_transaction_defect(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_transaction_defect, '__module__', "dex_connectors.paddle.paddlemock")

def create_transaction_retry(failure: Failure, after_seconds: float = 0) -> Case[TransactionStatus]:
    return Case.retry(failure, after_seconds)

setattr(create_transaction_retry, '__module__', "dex_connectors.paddle.paddlemock")

def create_transaction_created_default() -> Case[TransactionStatus]:
    return Case.branch_result(CREATED, TransactionStatus(id='txn_01hv8wptq8987qeep44cyrewp9', status='draft', currency_code='USD'))

setattr(create_transaction_created_default, '__module__', "dex_connectors.paddle.paddlemock")

def update_transaction_updated(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_transaction_updated, '__module__', "dex_connectors.paddle.paddlemock")

def update_transaction_not_found(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_transaction_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def update_transaction_provider_rejected(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_transaction_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def update_transaction_invalid_response(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_transaction_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def update_transaction_defect(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_transaction_defect, '__module__', "dex_connectors.paddle.paddlemock")

def update_transaction_retry(failure: Failure, after_seconds: float = 0) -> Case[TransactionStatus]:
    return Case.retry(failure, after_seconds)

setattr(update_transaction_retry, '__module__', "dex_connectors.paddle.paddlemock")

def update_transaction_updated_default() -> Case[TransactionStatus]:
    return Case.branch_result(UPDATED, TransactionStatus(id='txn_01hv8wptq8987qeep44cyrewp9', status='ready', currency_code='USD'))

setattr(update_transaction_updated_default, '__module__', "dex_connectors.paddle.paddlemock")

def cancel_transaction_canceled(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(CANCELED, value, failure)

setattr(cancel_transaction_canceled, '__module__', "dex_connectors.paddle.paddlemock")

def cancel_transaction_not_found(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_transaction_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def cancel_transaction_provider_rejected(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_transaction_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def cancel_transaction_invalid_response(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_transaction_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def cancel_transaction_defect(value: TransactionStatus, failure: Failure | None = None) -> Case[TransactionStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_transaction_defect, '__module__', "dex_connectors.paddle.paddlemock")

def cancel_transaction_retry(failure: Failure, after_seconds: float = 0) -> Case[TransactionStatus]:
    return Case.retry(failure, after_seconds)

setattr(cancel_transaction_retry, '__module__', "dex_connectors.paddle.paddlemock")

def cancel_transaction_canceled_default() -> Case[TransactionStatus]:
    return Case.branch_result(CANCELED, TransactionStatus(id='txn_01hv8wptq8987qeep44cyrewp9', status='canceled', currency_code='USD'))

setattr(cancel_transaction_canceled_default, '__module__', "dex_connectors.paddle.paddlemock")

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

def set_next_billing_date_updated(value: PaddleSubscription, failure: Failure | None = None) -> Case[PaddleSubscription]:
    return Case.branch_result(UPDATED, value, failure)

setattr(set_next_billing_date_updated, '__module__', "dex_connectors.paddle.paddlemock")

def set_next_billing_date_not_found(value: PaddleSubscription, failure: Failure | None = None) -> Case[PaddleSubscription]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(set_next_billing_date_not_found, '__module__', "dex_connectors.paddle.paddlemock")

def set_next_billing_date_provider_rejected(value: PaddleSubscription, failure: Failure | None = None) -> Case[PaddleSubscription]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_next_billing_date_provider_rejected, '__module__', "dex_connectors.paddle.paddlemock")

def set_next_billing_date_invalid_response(value: PaddleSubscription, failure: Failure | None = None) -> Case[PaddleSubscription]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_next_billing_date_invalid_response, '__module__', "dex_connectors.paddle.paddlemock")

def set_next_billing_date_defect(value: PaddleSubscription, failure: Failure | None = None) -> Case[PaddleSubscription]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_next_billing_date_defect, '__module__', "dex_connectors.paddle.paddlemock")

def set_next_billing_date_retry(failure: Failure, after_seconds: float = 0) -> Case[PaddleSubscription]:
    return Case.retry(failure, after_seconds)

setattr(set_next_billing_date_retry, '__module__', "dex_connectors.paddle.paddlemock")

def set_next_billing_date_updated_default() -> Case[PaddleSubscription]:
    return Case.branch_result(UPDATED, PaddleSubscription(id='sub_01hv8y5ehszzq0yv20ttx3166y', status='active', next_billed_at='2030-06-12T10:37:59Z'))

setattr(set_next_billing_date_updated_default, '__module__', "dex_connectors.paddle.paddlemock")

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
        self.create_customer_script: Mutation[CreateCustomerInput, PaddleCustomer] = Mutation(CREATE_CUSTOMER_DEFINITION)
        self.create_customer_script.default(create_customer_created_default())
        self.update_customer_script: Mutation[UpdateCustomerInput, PaddleCustomer] = Mutation(UPDATE_CUSTOMER_DEFINITION)
        self.update_customer_script.default(update_customer_updated_default())
        self.archive_customer_script: Mutation[CustomerIDInput, PaddleCustomer] = Mutation(ARCHIVE_CUSTOMER_DEFINITION)
        self.archive_customer_script.default(archive_customer_archived_default())
        self.list_discounts_script: Query[ListDiscountsInput, DiscountPage] = Query(LIST_DISCOUNTS_DEFINITION)
        self.list_discounts_script.default(list_discounts_listed_default())
        self.get_discount_script: Query[DiscountIDInput, PaddleDiscount] = Query(GET_DISCOUNT_DEFINITION)
        self.get_discount_script.default(get_discount_found_default())
        self.create_discount_script: Mutation[CreateDiscountInput, PaddleDiscount] = Mutation(CREATE_DISCOUNT_DEFINITION)
        self.create_discount_script.default(create_discount_created_default())
        self.update_discount_script: Mutation[UpdateDiscountInput, PaddleDiscount] = Mutation(UPDATE_DISCOUNT_DEFINITION)
        self.update_discount_script.default(update_discount_updated_default())
        self.archive_discount_script: Mutation[DiscountIDInput, PaddleDiscount] = Mutation(ARCHIVE_DISCOUNT_DEFINITION)
        self.archive_discount_script.default(archive_discount_archived_default())
        self.list_products_script: Query[ListProductsInput, ProductPage] = Query(LIST_PRODUCTS_DEFINITION)
        self.list_products_script.default(list_products_listed_default())
        self.get_product_script: Query[ProductIDInput, PaddleProduct] = Query(GET_PRODUCT_DEFINITION)
        self.get_product_script.default(get_product_found_default())
        self.create_product_script: Mutation[CreateProductInput, PaddleProduct] = Mutation(CREATE_PRODUCT_DEFINITION)
        self.create_product_script.default(create_product_created_default())
        self.update_product_script: Mutation[UpdateProductInput, PaddleProduct] = Mutation(UPDATE_PRODUCT_DEFINITION)
        self.update_product_script.default(update_product_updated_default())
        self.archive_product_script: Mutation[ProductIDInput, PaddleProduct] = Mutation(ARCHIVE_PRODUCT_DEFINITION)
        self.archive_product_script.default(archive_product_archived_default())
        self.list_prices_script: Query[ListPricesInput, PricePage] = Query(LIST_PRICES_DEFINITION)
        self.list_prices_script.default(list_prices_listed_default())
        self.get_price_script: Query[PriceIDInput, PaddlePrice] = Query(GET_PRICE_DEFINITION)
        self.get_price_script.default(get_price_found_default())
        self.create_price_script: Mutation[CreatePriceInput, PaddlePrice] = Mutation(CREATE_PRICE_DEFINITION)
        self.create_price_script.default(create_price_created_default())
        self.update_price_script: Mutation[UpdatePriceInput, PaddlePrice] = Mutation(UPDATE_PRICE_DEFINITION)
        self.update_price_script.default(update_price_updated_default())
        self.archive_price_script: Mutation[PriceIDInput, PaddlePrice] = Mutation(ARCHIVE_PRICE_DEFINITION)
        self.archive_price_script.default(archive_price_archived_default())
        self.list_transactions_script: Query[ListTransactionsInput, TransactionPage] = Query(LIST_TRANSACTIONS_DEFINITION)
        self.list_transactions_script.default(list_transactions_listed_default())
        self.create_transaction_script: Mutation[CreateTransactionInput, TransactionStatus] = Mutation(CREATE_TRANSACTION_DEFINITION)
        self.create_transaction_script.default(create_transaction_created_default())
        self.update_transaction_script: Mutation[UpdateTransactionInput, TransactionStatus] = Mutation(UPDATE_TRANSACTION_DEFINITION)
        self.update_transaction_script.default(update_transaction_updated_default())
        self.cancel_transaction_script: Mutation[GetTransactionInput, TransactionStatus] = Mutation(CANCEL_TRANSACTION_DEFINITION)
        self.cancel_transaction_script.default(cancel_transaction_canceled_default())
        self.list_subscriptions_script: Query[ListSubscriptionsInput, SubscriptionPage] = Query(LIST_SUBSCRIPTIONS_DEFINITION)
        self.list_subscriptions_script.default(list_subscriptions_listed_default())
        self.get_subscription_script: Query[SubscriptionIDInput, PaddleSubscription] = Query(GET_SUBSCRIPTION_DEFINITION)
        self.get_subscription_script.default(get_subscription_found_default())
        self.set_next_billing_date_script: Mutation[SetNextBillingDateInput, PaddleSubscription] = Mutation(SET_NEXT_BILLING_DATE_DEFINITION)
        self.set_next_billing_date_script.default(set_next_billing_date_updated_default())
        self.get_transaction_script: Query[GetTransactionInput, TransactionStatus] = Query(GET_TRANSACTION_DEFINITION)
        self.get_transaction_script.default(get_transaction_found_default())
        self._connection = new_connection_with_operations(
            list_customers=self.list_customers_script,
            get_customer=self.get_customer_script,
            create_customer=self.create_customer_script,
            update_customer=self.update_customer_script,
            archive_customer=self.archive_customer_script,
            list_discounts=self.list_discounts_script,
            get_discount=self.get_discount_script,
            create_discount=self.create_discount_script,
            update_discount=self.update_discount_script,
            archive_discount=self.archive_discount_script,
            list_products=self.list_products_script,
            get_product=self.get_product_script,
            create_product=self.create_product_script,
            update_product=self.update_product_script,
            archive_product=self.archive_product_script,
            list_prices=self.list_prices_script,
            get_price=self.get_price_script,
            create_price=self.create_price_script,
            update_price=self.update_price_script,
            archive_price=self.archive_price_script,
            list_transactions=self.list_transactions_script,
            create_transaction=self.create_transaction_script,
            update_transaction=self.update_transaction_script,
            cancel_transaction=self.cancel_transaction_script,
            list_subscriptions=self.list_subscriptions_script,
            get_subscription=self.get_subscription_script,
            set_next_billing_date=self.set_next_billing_date_script,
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
    "create_customer_created",
    "create_customer_uncertain",
    "create_customer_provider_rejected",
    "create_customer_defect",
    "create_customer_retry",
    "create_customer_created_default",
    "update_customer_updated",
    "update_customer_not_found",
    "update_customer_provider_rejected",
    "update_customer_invalid_response",
    "update_customer_defect",
    "update_customer_retry",
    "update_customer_updated_default",
    "archive_customer_archived",
    "archive_customer_not_found",
    "archive_customer_provider_rejected",
    "archive_customer_invalid_response",
    "archive_customer_defect",
    "archive_customer_retry",
    "archive_customer_archived_default",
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
    "create_discount_created",
    "create_discount_uncertain",
    "create_discount_provider_rejected",
    "create_discount_defect",
    "create_discount_retry",
    "create_discount_created_default",
    "update_discount_updated",
    "update_discount_not_found",
    "update_discount_provider_rejected",
    "update_discount_invalid_response",
    "update_discount_defect",
    "update_discount_retry",
    "update_discount_updated_default",
    "archive_discount_archived",
    "archive_discount_not_found",
    "archive_discount_provider_rejected",
    "archive_discount_invalid_response",
    "archive_discount_defect",
    "archive_discount_retry",
    "archive_discount_archived_default",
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
    "create_product_created",
    "create_product_uncertain",
    "create_product_provider_rejected",
    "create_product_defect",
    "create_product_retry",
    "create_product_created_default",
    "update_product_updated",
    "update_product_not_found",
    "update_product_provider_rejected",
    "update_product_invalid_response",
    "update_product_defect",
    "update_product_retry",
    "update_product_updated_default",
    "archive_product_archived",
    "archive_product_not_found",
    "archive_product_provider_rejected",
    "archive_product_invalid_response",
    "archive_product_defect",
    "archive_product_retry",
    "archive_product_archived_default",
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
    "create_price_created",
    "create_price_uncertain",
    "create_price_provider_rejected",
    "create_price_defect",
    "create_price_retry",
    "create_price_created_default",
    "update_price_updated",
    "update_price_not_found",
    "update_price_provider_rejected",
    "update_price_invalid_response",
    "update_price_defect",
    "update_price_retry",
    "update_price_updated_default",
    "archive_price_archived",
    "archive_price_not_found",
    "archive_price_provider_rejected",
    "archive_price_invalid_response",
    "archive_price_defect",
    "archive_price_retry",
    "archive_price_archived_default",
    "list_transactions_listed",
    "list_transactions_provider_rejected",
    "list_transactions_invalid_response",
    "list_transactions_defect",
    "list_transactions_retry",
    "list_transactions_listed_default",
    "create_transaction_created",
    "create_transaction_uncertain",
    "create_transaction_provider_rejected",
    "create_transaction_defect",
    "create_transaction_retry",
    "create_transaction_created_default",
    "update_transaction_updated",
    "update_transaction_not_found",
    "update_transaction_provider_rejected",
    "update_transaction_invalid_response",
    "update_transaction_defect",
    "update_transaction_retry",
    "update_transaction_updated_default",
    "cancel_transaction_canceled",
    "cancel_transaction_not_found",
    "cancel_transaction_provider_rejected",
    "cancel_transaction_invalid_response",
    "cancel_transaction_defect",
    "cancel_transaction_retry",
    "cancel_transaction_canceled_default",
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
    "set_next_billing_date_updated",
    "set_next_billing_date_not_found",
    "set_next_billing_date_provider_rejected",
    "set_next_billing_date_invalid_response",
    "set_next_billing_date_defect",
    "set_next_billing_date_retry",
    "set_next_billing_date_updated_default",
    "get_transaction_found",
    "get_transaction_not_found",
    "get_transaction_provider_rejected",
    "get_transaction_invalid_response",
    "get_transaction_defect",
    "get_transaction_retry",
    "get_transaction_found_default",
]
