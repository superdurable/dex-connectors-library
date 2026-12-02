# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CountOrdersInput, CreateOrderInput, CreateProductInput, DeleteOrderInput, DeleteProductInput, DeletedOrder, DeletedProduct, GetOrderInput, GetProductInput, ListOrdersInput, ListProductsInput, Order, OrderCount, OrderLineItem, OrderPage, Product, ProductPage, UpdateOrderInput, UpdateProductInput
from .definitions import CONNECTOR_ID, COUNTED, COUNT_ORDERS_DEFINITION, CREATED, CREATE_ORDER_DEFINITION, CREATE_PRODUCT_DEFINITION, DEFECT, DELETED, DELETE_ORDER_DEFINITION, DELETE_PRODUCT_DEFINITION, FOUND, GET_ORDER_DEFINITION, GET_PRODUCT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ORDERS_DEFINITION, LIST_PRODUCTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_ORDER_DEFINITION, UPDATE_PRODUCT_DEFINITION

def get_order_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_order_found, '__module__', "dex_connectors.shopify.shopifymock")

def get_order_not_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_order_not_found, '__module__', "dex_connectors.shopify.shopifymock")

def get_order_provider_rejected(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_order_provider_rejected, '__module__', "dex_connectors.shopify.shopifymock")

def get_order_invalid_response(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_order_invalid_response, '__module__', "dex_connectors.shopify.shopifymock")

def get_order_defect(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_order_defect, '__module__', "dex_connectors.shopify.shopifymock")

def get_order_retry(failure: Failure, after_seconds: float = 0) -> Case[Order]:
    return Case.retry(failure, after_seconds)

setattr(get_order_retry, '__module__', "dex_connectors.shopify.shopifymock")

def get_order_default_answer() -> Case[Order]:
    return Case.branch_result(FOUND, Order(id=101, name='#101', financial_status='paid', total_price='29.00', currency='USD'))

setattr(get_order_default_answer, '__module__', "dex_connectors.shopify.shopifymock")

def list_orders_listed(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_orders_listed, '__module__', "dex_connectors.shopify.shopifymock")

def list_orders_not_found(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_orders_not_found, '__module__', "dex_connectors.shopify.shopifymock")

def list_orders_provider_rejected(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_orders_provider_rejected, '__module__', "dex_connectors.shopify.shopifymock")

def list_orders_invalid_response(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_orders_invalid_response, '__module__', "dex_connectors.shopify.shopifymock")

def list_orders_defect(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_orders_defect, '__module__', "dex_connectors.shopify.shopifymock")

def list_orders_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderPage]:
    return Case.retry(failure, after_seconds)

setattr(list_orders_retry, '__module__', "dex_connectors.shopify.shopifymock")

def list_orders_default_answer() -> Case[OrderPage]:
    return Case.branch_result(LISTED, OrderPage(orders=(Order(id=101, name='#101', financial_status='paid', total_price='29.00', currency='USD'),)))

setattr(list_orders_default_answer, '__module__', "dex_connectors.shopify.shopifymock")

def count_orders_counted(value: OrderCount, failure: Failure | None = None) -> Case[OrderCount]:
    return Case.branch_result(COUNTED, value, failure)

setattr(count_orders_counted, '__module__', "dex_connectors.shopify.shopifymock")

def count_orders_not_found(value: OrderCount, failure: Failure | None = None) -> Case[OrderCount]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(count_orders_not_found, '__module__', "dex_connectors.shopify.shopifymock")

def count_orders_provider_rejected(value: OrderCount, failure: Failure | None = None) -> Case[OrderCount]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(count_orders_provider_rejected, '__module__', "dex_connectors.shopify.shopifymock")

def count_orders_invalid_response(value: OrderCount, failure: Failure | None = None) -> Case[OrderCount]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(count_orders_invalid_response, '__module__', "dex_connectors.shopify.shopifymock")

def count_orders_defect(value: OrderCount, failure: Failure | None = None) -> Case[OrderCount]:
    return Case.branch_result(DEFECT, value, failure)

setattr(count_orders_defect, '__module__', "dex_connectors.shopify.shopifymock")

def count_orders_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderCount]:
    return Case.retry(failure, after_seconds)

setattr(count_orders_retry, '__module__', "dex_connectors.shopify.shopifymock")

def count_orders_default_answer() -> Case[OrderCount]:
    return Case.branch_result(COUNTED, OrderCount(count=1))

setattr(count_orders_default_answer, '__module__', "dex_connectors.shopify.shopifymock")

def create_order_created(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_order_created, '__module__', "dex_connectors.shopify.shopifymock")

def create_order_provider_rejected(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_order_provider_rejected, '__module__', "dex_connectors.shopify.shopifymock")

def create_order_uncertain(value: Order, failure: Failure) -> Case[Order]:
    return Case.uncertain(value, failure)

setattr(create_order_uncertain, '__module__', "dex_connectors.shopify.shopifymock")

def create_order_defect(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_order_defect, '__module__', "dex_connectors.shopify.shopifymock")

def create_order_retry(failure: Failure, after_seconds: float = 0) -> Case[Order]:
    return Case.retry(failure, after_seconds)

setattr(create_order_retry, '__module__', "dex_connectors.shopify.shopifymock")

def create_order_created_order() -> Case[Order]:
    return Case.branch_result(CREATED, Order(id=102, name='#102', financial_status='pending', total_price='29.00', currency='USD'))

setattr(create_order_created_order, '__module__', "dex_connectors.shopify.shopifymock")

def update_order_updated(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_order_updated, '__module__', "dex_connectors.shopify.shopifymock")

def update_order_not_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_order_not_found, '__module__', "dex_connectors.shopify.shopifymock")

def update_order_provider_rejected(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_order_provider_rejected, '__module__', "dex_connectors.shopify.shopifymock")

def update_order_invalid_response(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_order_invalid_response, '__module__', "dex_connectors.shopify.shopifymock")

def update_order_defect(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_order_defect, '__module__', "dex_connectors.shopify.shopifymock")

def update_order_retry(failure: Failure, after_seconds: float = 0) -> Case[Order]:
    return Case.retry(failure, after_seconds)

setattr(update_order_retry, '__module__', "dex_connectors.shopify.shopifymock")

def update_order_updated_order() -> Case[Order]:
    return Case.branch_result(UPDATED, Order(id=101, name='#101', financial_status='paid', total_price='29.00', currency='USD'))

setattr(update_order_updated_order, '__module__', "dex_connectors.shopify.shopifymock")

def delete_order_deleted(value: DeletedOrder, failure: Failure | None = None) -> Case[DeletedOrder]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_order_deleted, '__module__', "dex_connectors.shopify.shopifymock")

def delete_order_not_found(value: DeletedOrder, failure: Failure | None = None) -> Case[DeletedOrder]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_order_not_found, '__module__', "dex_connectors.shopify.shopifymock")

def delete_order_provider_rejected(value: DeletedOrder, failure: Failure | None = None) -> Case[DeletedOrder]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_order_provider_rejected, '__module__', "dex_connectors.shopify.shopifymock")

def delete_order_defect(value: DeletedOrder, failure: Failure | None = None) -> Case[DeletedOrder]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_order_defect, '__module__', "dex_connectors.shopify.shopifymock")

def delete_order_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedOrder]:
    return Case.retry(failure, after_seconds)

setattr(delete_order_retry, '__module__', "dex_connectors.shopify.shopifymock")

def delete_order_deleted_order() -> Case[DeletedOrder]:
    return Case.branch_result(DELETED, DeletedOrder(order_id=101))

setattr(delete_order_deleted_order, '__module__', "dex_connectors.shopify.shopifymock")

def get_product_found(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_product_found, '__module__', "dex_connectors.shopify.shopifymock")

def get_product_not_found(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_product_not_found, '__module__', "dex_connectors.shopify.shopifymock")

def get_product_provider_rejected(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_product_provider_rejected, '__module__', "dex_connectors.shopify.shopifymock")

def get_product_invalid_response(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_product_invalid_response, '__module__', "dex_connectors.shopify.shopifymock")

def get_product_defect(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_product_defect, '__module__', "dex_connectors.shopify.shopifymock")

def get_product_retry(failure: Failure, after_seconds: float = 0) -> Case[Product]:
    return Case.retry(failure, after_seconds)

setattr(get_product_retry, '__module__', "dex_connectors.shopify.shopifymock")

def get_product_found_product() -> Case[Product]:
    return Case.branch_result(FOUND, Product(id=201, title='Sample Product', status='active'))

setattr(get_product_found_product, '__module__', "dex_connectors.shopify.shopifymock")

def list_products_listed(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_products_listed, '__module__', "dex_connectors.shopify.shopifymock")

def list_products_not_found(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_products_not_found, '__module__', "dex_connectors.shopify.shopifymock")

def list_products_provider_rejected(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_products_provider_rejected, '__module__', "dex_connectors.shopify.shopifymock")

def list_products_invalid_response(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_products_invalid_response, '__module__', "dex_connectors.shopify.shopifymock")

def list_products_defect(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_products_defect, '__module__', "dex_connectors.shopify.shopifymock")

def list_products_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductPage]:
    return Case.retry(failure, after_seconds)

setattr(list_products_retry, '__module__', "dex_connectors.shopify.shopifymock")

def list_products_listed_products() -> Case[ProductPage]:
    return Case.branch_result(LISTED, ProductPage(products=(Product(id=201, title='Sample Product', status='active'),)))

setattr(list_products_listed_products, '__module__', "dex_connectors.shopify.shopifymock")

def create_product_created(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_product_created, '__module__', "dex_connectors.shopify.shopifymock")

def create_product_provider_rejected(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_product_provider_rejected, '__module__', "dex_connectors.shopify.shopifymock")

def create_product_uncertain(value: Product, failure: Failure) -> Case[Product]:
    return Case.uncertain(value, failure)

setattr(create_product_uncertain, '__module__', "dex_connectors.shopify.shopifymock")

def create_product_defect(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_product_defect, '__module__', "dex_connectors.shopify.shopifymock")

def create_product_retry(failure: Failure, after_seconds: float = 0) -> Case[Product]:
    return Case.retry(failure, after_seconds)

setattr(create_product_retry, '__module__', "dex_connectors.shopify.shopifymock")

def create_product_created_product() -> Case[Product]:
    return Case.branch_result(CREATED, Product(id=202, title='New Product', status='draft'))

setattr(create_product_created_product, '__module__', "dex_connectors.shopify.shopifymock")

def update_product_updated(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_product_updated, '__module__', "dex_connectors.shopify.shopifymock")

def update_product_not_found(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_product_not_found, '__module__', "dex_connectors.shopify.shopifymock")

def update_product_provider_rejected(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_product_provider_rejected, '__module__', "dex_connectors.shopify.shopifymock")

def update_product_invalid_response(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_product_invalid_response, '__module__', "dex_connectors.shopify.shopifymock")

def update_product_defect(value: Product, failure: Failure | None = None) -> Case[Product]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_product_defect, '__module__', "dex_connectors.shopify.shopifymock")

def update_product_retry(failure: Failure, after_seconds: float = 0) -> Case[Product]:
    return Case.retry(failure, after_seconds)

setattr(update_product_retry, '__module__', "dex_connectors.shopify.shopifymock")

def update_product_updated_product() -> Case[Product]:
    return Case.branch_result(UPDATED, Product(id=201, title='Updated Product', status='active'))

setattr(update_product_updated_product, '__module__', "dex_connectors.shopify.shopifymock")

def delete_product_deleted(value: DeletedProduct, failure: Failure | None = None) -> Case[DeletedProduct]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_product_deleted, '__module__', "dex_connectors.shopify.shopifymock")

def delete_product_not_found(value: DeletedProduct, failure: Failure | None = None) -> Case[DeletedProduct]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_product_not_found, '__module__', "dex_connectors.shopify.shopifymock")

def delete_product_provider_rejected(value: DeletedProduct, failure: Failure | None = None) -> Case[DeletedProduct]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_product_provider_rejected, '__module__', "dex_connectors.shopify.shopifymock")

def delete_product_defect(value: DeletedProduct, failure: Failure | None = None) -> Case[DeletedProduct]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_product_defect, '__module__', "dex_connectors.shopify.shopifymock")

def delete_product_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedProduct]:
    return Case.retry(failure, after_seconds)

setattr(delete_product_retry, '__module__', "dex_connectors.shopify.shopifymock")

def delete_product_deleted_product() -> Case[DeletedProduct]:
    return Case.branch_result(DELETED, DeletedProduct(product_id=201))

setattr(delete_product_deleted_product, '__module__', "dex_connectors.shopify.shopifymock")


class Mock:

    def __init__(self, connection_name: str = "shopify") -> None:
        self.get_order_script: Query[GetOrderInput, Order] = Query(GET_ORDER_DEFINITION)
        self.get_order_script.default(get_order_default_answer())
        self.list_orders_script: Query[ListOrdersInput, OrderPage] = Query(LIST_ORDERS_DEFINITION)
        self.list_orders_script.default(list_orders_default_answer())
        self.count_orders_script: Query[CountOrdersInput, OrderCount] = Query(COUNT_ORDERS_DEFINITION)
        self.count_orders_script.default(count_orders_default_answer())
        self.create_order_script: Mutation[CreateOrderInput, Order] = Mutation(CREATE_ORDER_DEFINITION)
        self.create_order_script.default(create_order_created_order())
        self.update_order_script: Mutation[UpdateOrderInput, Order] = Mutation(UPDATE_ORDER_DEFINITION)
        self.update_order_script.default(update_order_updated_order())
        self.delete_order_script: Mutation[DeleteOrderInput, DeletedOrder] = Mutation(DELETE_ORDER_DEFINITION)
        self.delete_order_script.default(delete_order_deleted_order())
        self.get_product_script: Query[GetProductInput, Product] = Query(GET_PRODUCT_DEFINITION)
        self.get_product_script.default(get_product_found_product())
        self.list_products_script: Query[ListProductsInput, ProductPage] = Query(LIST_PRODUCTS_DEFINITION)
        self.list_products_script.default(list_products_listed_products())
        self.create_product_script: Mutation[CreateProductInput, Product] = Mutation(CREATE_PRODUCT_DEFINITION)
        self.create_product_script.default(create_product_created_product())
        self.update_product_script: Mutation[UpdateProductInput, Product] = Mutation(UPDATE_PRODUCT_DEFINITION)
        self.update_product_script.default(update_product_updated_product())
        self.delete_product_script: Mutation[DeleteProductInput, DeletedProduct] = Mutation(DELETE_PRODUCT_DEFINITION)
        self.delete_product_script.default(delete_product_deleted_product())
        self._connection = new_connection_with_operations(
            get_order=self.get_order_script,
            list_orders=self.list_orders_script,
            count_orders=self.count_orders_script,
            create_order=self.create_order_script,
            update_order=self.update_order_script,
            delete_order=self.delete_order_script,
            get_product=self.get_product_script,
            list_products=self.list_products_script,
            create_product=self.create_product_script,
            update_product=self.update_product_script,
            delete_product=self.delete_product_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.shopify.shopifymock")

__all__ = [
    "Mock",
    "get_order_found",
    "get_order_not_found",
    "get_order_provider_rejected",
    "get_order_invalid_response",
    "get_order_defect",
    "get_order_retry",
    "get_order_default_answer",
    "list_orders_listed",
    "list_orders_not_found",
    "list_orders_provider_rejected",
    "list_orders_invalid_response",
    "list_orders_defect",
    "list_orders_retry",
    "list_orders_default_answer",
    "count_orders_counted",
    "count_orders_not_found",
    "count_orders_provider_rejected",
    "count_orders_invalid_response",
    "count_orders_defect",
    "count_orders_retry",
    "count_orders_default_answer",
    "create_order_created",
    "create_order_provider_rejected",
    "create_order_uncertain",
    "create_order_defect",
    "create_order_retry",
    "create_order_created_order",
    "update_order_updated",
    "update_order_not_found",
    "update_order_provider_rejected",
    "update_order_invalid_response",
    "update_order_defect",
    "update_order_retry",
    "update_order_updated_order",
    "delete_order_deleted",
    "delete_order_not_found",
    "delete_order_provider_rejected",
    "delete_order_defect",
    "delete_order_retry",
    "delete_order_deleted_order",
    "get_product_found",
    "get_product_not_found",
    "get_product_provider_rejected",
    "get_product_invalid_response",
    "get_product_defect",
    "get_product_retry",
    "get_product_found_product",
    "list_products_listed",
    "list_products_not_found",
    "list_products_provider_rejected",
    "list_products_invalid_response",
    "list_products_defect",
    "list_products_retry",
    "list_products_listed_products",
    "create_product_created",
    "create_product_provider_rejected",
    "create_product_uncertain",
    "create_product_defect",
    "create_product_retry",
    "create_product_created_product",
    "update_product_updated",
    "update_product_not_found",
    "update_product_provider_rejected",
    "update_product_invalid_response",
    "update_product_defect",
    "update_product_retry",
    "update_product_updated_product",
    "delete_product_deleted",
    "delete_product_not_found",
    "delete_product_provider_rejected",
    "delete_product_defect",
    "delete_product_retry",
    "delete_product_deleted_product",
]
