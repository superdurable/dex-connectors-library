# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CreateCustomerInput, CreateOrderInput, CreateProductInput, Customer, CustomerPage, DeleteCustomerInput, DeleteOrderInput, DeleteProductInput, GetCustomerInput, GetOrderInput, GetProductInput, ListCustomersInput, ListOrdersInput, ListProductsInput, Order, OrderLineItem, OrderPage, Product, ProductPage, UpdateCustomerInput, UpdateOrderInput, UpdateProductInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_CUSTOMER_DEFINITION, CREATE_ORDER_DEFINITION, CREATE_PRODUCT_DEFINITION, DEFECT, DELETED, DELETE_CUSTOMER_DEFINITION, DELETE_ORDER_DEFINITION, DELETE_PRODUCT_DEFINITION, FOUND, GET_CUSTOMER_DEFINITION, GET_ORDER_DEFINITION, GET_PRODUCT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CUSTOMERS_DEFINITION, LIST_ORDERS_DEFINITION, LIST_PRODUCTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_CUSTOMER_DEFINITION, UPDATE_ORDER_DEFINITION, UPDATE_PRODUCT_DEFINITION

def list_orders_listed(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_orders_listed, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_orders_not_found(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_orders_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_orders_provider_rejected(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_orders_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_orders_invalid_response(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_orders_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_orders_defect(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_orders_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_orders_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderPage]:
    return Case.retry(failure, after_seconds)

setattr(list_orders_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_orders_default_answer() -> Case[OrderPage]:
    return Case.branch_result(LISTED, OrderPage(orders=(Order(id=101, status='processing', total='29.00', currency='USD'),)))

setattr(list_orders_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_order_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_order_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_order_not_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_order_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_order_provider_rejected(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_order_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_order_invalid_response(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_order_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_order_defect(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_order_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_order_retry(failure: Failure, after_seconds: float = 0) -> Case[Order]:
    return Case.retry(failure, after_seconds)

setattr(get_order_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_order_default_answer() -> Case[Order]:
    return Case.branch_result(FOUND, Order(id=101, status='processing', total='29.00', currency='USD'))

setattr(get_order_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_order_created(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_order_created, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_order_provider_rejected(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_order_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_order_invalid_response(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_order_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_order_uncertain(value: Order, failure: Failure) -> Case[Order]:
    return Case.uncertain(value, failure)

setattr(create_order_uncertain, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_order_defect(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_order_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_order_retry(failure: Failure, after_seconds: float = 0) -> Case[Order]:
    return Case.retry(failure, after_seconds)

setattr(create_order_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_order_default_answer() -> Case[Order]:
    return Case.branch_result(CREATED, Order(id=102, status='pending', total='29.00', currency='USD'))

setattr(create_order_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_order_updated(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_order_updated, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_order_not_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_order_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_order_provider_rejected(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_order_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_order_invalid_response(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_order_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_order_defect(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_order_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_order_retry(failure: Failure, after_seconds: float = 0) -> Case[Order]:
    return Case.retry(failure, after_seconds)

setattr(update_order_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_order_default_answer() -> Case[Order]:
    return Case.branch_result(UPDATED, Order(id=101, status='completed', total='29.00', currency='USD'))

setattr(update_order_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_customers_listed(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_customers_listed, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_customers_not_found(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_customers_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_customers_provider_rejected(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_customers_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_customers_invalid_response(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_customers_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_customers_defect(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_customers_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_customers_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerPage]:
    return Case.retry(failure, after_seconds)

setattr(list_customers_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_customers_default_answer() -> Case[CustomerPage]:
    return Case.branch_result(LISTED, CustomerPage(customers=(Customer(id=11, email='sample@example.com', first_name='Ava', last_name='Lee'),)))

setattr(list_customers_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_customer_found(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_customer_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_customer_not_found(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_customer_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_customer_provider_rejected(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_customer_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_customer_invalid_response(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_customer_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_customer_defect(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_customer_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[Customer]:
    return Case.retry(failure, after_seconds)

setattr(get_customer_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_customer_default_answer() -> Case[Customer]:
    return Case.branch_result(FOUND, Customer(id=11, email='sample@example.com', first_name='Ava', last_name='Lee'))

setattr(get_customer_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_customer_created(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_customer_created, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_customer_not_found(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(create_customer_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_customer_provider_rejected(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_customer_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_customer_invalid_response(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_customer_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_customer_uncertain(value: Customer, failure: Failure) -> Case[Customer]:
    return Case.uncertain(value, failure)

setattr(create_customer_uncertain, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_customer_defect(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_customer_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[Customer]:
    return Case.retry(failure, after_seconds)

setattr(create_customer_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_customer_default_answer() -> Case[Customer]:
    return Case.branch_result(CREATED, Customer(id=11, email='sample@example.com', first_name='Ava', last_name='Lee'))

setattr(create_customer_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_customer_updated(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_customer_updated, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_customer_not_found(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_customer_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_customer_provider_rejected(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_customer_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_customer_invalid_response(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_customer_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_customer_defect(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_customer_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[Customer]:
    return Case.retry(failure, after_seconds)

setattr(update_customer_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_customer_default_answer() -> Case[Customer]:
    return Case.branch_result(UPDATED, Customer(id=11, email='sample@example.com', first_name='Ava', last_name='Lee'))

setattr(update_customer_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_customer_deleted(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_customer_deleted, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_customer_not_found(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_customer_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_customer_provider_rejected(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_customer_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_customer_invalid_response(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_customer_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_customer_defect(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_customer_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[Customer]:
    return Case.retry(failure, after_seconds)

setattr(delete_customer_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_customer_default_answer() -> Case[Customer]:
    return Case.branch_result(DELETED, Customer(id=11, email='sample@example.com', first_name='Ava', last_name='Lee'))

setattr(delete_customer_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_products_listed(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_products_listed, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_products_not_found(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_products_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_products_provider_rejected(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_products_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_products_invalid_response(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_products_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_products_defect(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_products_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_products_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductPage]:
    return Case.retry(failure, after_seconds)

setattr(list_products_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def list_products_default_answer() -> Case[ProductPage]:
    return Case.branch_result(LISTED, ProductPage(products=(Product(id=21, name='Sample mug', sku='MUG-21', regular_price='12.00'),)))

setattr(list_products_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_product_found(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_product_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_product_not_found(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_product_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_product_provider_rejected(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_product_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_product_invalid_response(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_product_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_product_defect(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_product_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_product_retry(failure: Failure, after_seconds: float = 0) -> Case[Product]:
    return Case.retry(failure, after_seconds)

setattr(get_product_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def get_product_default_answer() -> Case[Product]:
    return Case.branch_result(FOUND, Product(id=21, name='Sample mug', sku='MUG-21', regular_price='12.00'))

setattr(get_product_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_product_created(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_product_created, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_product_not_found(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(create_product_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_product_provider_rejected(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_product_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_product_invalid_response(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_product_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_product_uncertain(value: Product, failure: Failure) -> Case[Product]:
    return Case.uncertain(value, failure)

setattr(create_product_uncertain, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_product_defect(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_product_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_product_retry(failure: Failure, after_seconds: float = 0) -> Case[Product]:
    return Case.retry(failure, after_seconds)

setattr(create_product_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def create_product_default_answer() -> Case[Product]:
    return Case.branch_result(CREATED, Product(id=21, name='Sample mug', sku='MUG-21', regular_price='12.00'))

setattr(create_product_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_product_updated(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_product_updated, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_product_not_found(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_product_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_product_provider_rejected(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_product_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_product_invalid_response(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_product_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_product_defect(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_product_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_product_retry(failure: Failure, after_seconds: float = 0) -> Case[Product]:
    return Case.retry(failure, after_seconds)

setattr(update_product_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def update_product_default_answer() -> Case[Product]:
    return Case.branch_result(UPDATED, Product(id=21, name='Sample mug', sku='MUG-21', regular_price='12.00'))

setattr(update_product_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_product_deleted(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_product_deleted, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_product_not_found(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_product_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_product_provider_rejected(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_product_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_product_invalid_response(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_product_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_product_defect(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_product_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_product_retry(failure: Failure, after_seconds: float = 0) -> Case[Product]:
    return Case.retry(failure, after_seconds)

setattr(delete_product_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_product_default_answer() -> Case[Product]:
    return Case.branch_result(DELETED, Product(id=21, name='Sample mug', sku='MUG-21', regular_price='12.00'))

setattr(delete_product_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_order_deleted(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_order_deleted, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_order_not_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_order_not_found, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_order_provider_rejected(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_order_provider_rejected, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_order_invalid_response(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_order_invalid_response, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_order_defect(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_order_defect, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_order_retry(failure: Failure, after_seconds: float = 0) -> Case[Order]:
    return Case.retry(failure, after_seconds)

setattr(delete_order_retry, '__module__', "dex_connectors.woocommerce.woocommercemock")

def delete_order_default_answer() -> Case[Order]:
    return Case.branch_result(DELETED, Order(id=101, status='completed', total='29.00', currency='USD'))

setattr(delete_order_default_answer, '__module__', "dex_connectors.woocommerce.woocommercemock")


class Mock:

    def __init__(self, connection_name: str = "woocommerce") -> None:
        self.list_orders_script: Query[ListOrdersInput, OrderPage] = Query(LIST_ORDERS_DEFINITION)
        self.list_orders_script.default(list_orders_default_answer())
        self.get_order_script: Query[GetOrderInput, Order] = Query(GET_ORDER_DEFINITION)
        self.get_order_script.default(get_order_default_answer())
        self.create_order_script: Mutation[CreateOrderInput, Order] = Mutation(CREATE_ORDER_DEFINITION)
        self.create_order_script.default(create_order_default_answer())
        self.update_order_script: Mutation[UpdateOrderInput, Order] = Mutation(UPDATE_ORDER_DEFINITION)
        self.update_order_script.default(update_order_default_answer())
        self.list_customers_script: Query[ListCustomersInput, CustomerPage] = Query(LIST_CUSTOMERS_DEFINITION)
        self.list_customers_script.default(list_customers_default_answer())
        self.get_customer_script: Query[GetCustomerInput, Customer] = Query(GET_CUSTOMER_DEFINITION)
        self.get_customer_script.default(get_customer_default_answer())
        self.create_customer_script: Mutation[CreateCustomerInput, Customer] = Mutation(CREATE_CUSTOMER_DEFINITION)
        self.create_customer_script.default(create_customer_default_answer())
        self.update_customer_script: Mutation[UpdateCustomerInput, Customer] = Mutation(UPDATE_CUSTOMER_DEFINITION)
        self.update_customer_script.default(update_customer_default_answer())
        self.delete_customer_script: Mutation[DeleteCustomerInput, Customer] = Mutation(DELETE_CUSTOMER_DEFINITION)
        self.delete_customer_script.default(delete_customer_default_answer())
        self.list_products_script: Query[ListProductsInput, ProductPage] = Query(LIST_PRODUCTS_DEFINITION)
        self.list_products_script.default(list_products_default_answer())
        self.get_product_script: Query[GetProductInput, Product] = Query(GET_PRODUCT_DEFINITION)
        self.get_product_script.default(get_product_default_answer())
        self.create_product_script: Mutation[CreateProductInput, Product] = Mutation(CREATE_PRODUCT_DEFINITION)
        self.create_product_script.default(create_product_default_answer())
        self.update_product_script: Mutation[UpdateProductInput, Product] = Mutation(UPDATE_PRODUCT_DEFINITION)
        self.update_product_script.default(update_product_default_answer())
        self.delete_product_script: Mutation[DeleteProductInput, Product] = Mutation(DELETE_PRODUCT_DEFINITION)
        self.delete_product_script.default(delete_product_default_answer())
        self.delete_order_script: Mutation[DeleteOrderInput, Order] = Mutation(DELETE_ORDER_DEFINITION)
        self.delete_order_script.default(delete_order_default_answer())
        self._connection = new_connection_with_operations(
            list_orders=self.list_orders_script,
            get_order=self.get_order_script,
            create_order=self.create_order_script,
            update_order=self.update_order_script,
            list_customers=self.list_customers_script,
            get_customer=self.get_customer_script,
            create_customer=self.create_customer_script,
            update_customer=self.update_customer_script,
            delete_customer=self.delete_customer_script,
            list_products=self.list_products_script,
            get_product=self.get_product_script,
            create_product=self.create_product_script,
            update_product=self.update_product_script,
            delete_product=self.delete_product_script,
            delete_order=self.delete_order_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.woocommerce.woocommercemock")

__all__ = [
    "Mock",
    "list_orders_listed",
    "list_orders_not_found",
    "list_orders_provider_rejected",
    "list_orders_invalid_response",
    "list_orders_defect",
    "list_orders_retry",
    "list_orders_default_answer",
    "get_order_found",
    "get_order_not_found",
    "get_order_provider_rejected",
    "get_order_invalid_response",
    "get_order_defect",
    "get_order_retry",
    "get_order_default_answer",
    "create_order_created",
    "create_order_provider_rejected",
    "create_order_invalid_response",
    "create_order_uncertain",
    "create_order_defect",
    "create_order_retry",
    "create_order_default_answer",
    "update_order_updated",
    "update_order_not_found",
    "update_order_provider_rejected",
    "update_order_invalid_response",
    "update_order_defect",
    "update_order_retry",
    "update_order_default_answer",
    "list_customers_listed",
    "list_customers_not_found",
    "list_customers_provider_rejected",
    "list_customers_invalid_response",
    "list_customers_defect",
    "list_customers_retry",
    "list_customers_default_answer",
    "get_customer_found",
    "get_customer_not_found",
    "get_customer_provider_rejected",
    "get_customer_invalid_response",
    "get_customer_defect",
    "get_customer_retry",
    "get_customer_default_answer",
    "create_customer_created",
    "create_customer_not_found",
    "create_customer_provider_rejected",
    "create_customer_invalid_response",
    "create_customer_uncertain",
    "create_customer_defect",
    "create_customer_retry",
    "create_customer_default_answer",
    "update_customer_updated",
    "update_customer_not_found",
    "update_customer_provider_rejected",
    "update_customer_invalid_response",
    "update_customer_defect",
    "update_customer_retry",
    "update_customer_default_answer",
    "delete_customer_deleted",
    "delete_customer_not_found",
    "delete_customer_provider_rejected",
    "delete_customer_invalid_response",
    "delete_customer_defect",
    "delete_customer_retry",
    "delete_customer_default_answer",
    "list_products_listed",
    "list_products_not_found",
    "list_products_provider_rejected",
    "list_products_invalid_response",
    "list_products_defect",
    "list_products_retry",
    "list_products_default_answer",
    "get_product_found",
    "get_product_not_found",
    "get_product_provider_rejected",
    "get_product_invalid_response",
    "get_product_defect",
    "get_product_retry",
    "get_product_default_answer",
    "create_product_created",
    "create_product_not_found",
    "create_product_provider_rejected",
    "create_product_invalid_response",
    "create_product_uncertain",
    "create_product_defect",
    "create_product_retry",
    "create_product_default_answer",
    "update_product_updated",
    "update_product_not_found",
    "update_product_provider_rejected",
    "update_product_invalid_response",
    "update_product_defect",
    "update_product_retry",
    "update_product_default_answer",
    "delete_product_deleted",
    "delete_product_not_found",
    "delete_product_provider_rejected",
    "delete_product_invalid_response",
    "delete_product_defect",
    "delete_product_retry",
    "delete_product_default_answer",
    "delete_order_deleted",
    "delete_order_not_found",
    "delete_order_provider_rejected",
    "delete_order_invalid_response",
    "delete_order_defect",
    "delete_order_retry",
    "delete_order_default_answer",
]
