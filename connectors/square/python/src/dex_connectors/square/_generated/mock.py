# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CancelInvoiceInput, CancelPaymentInput, CatalogObject, CatalogPage, CompletePaymentInput, CreateCustomerInput, CreateInvoiceInput, CreateOrderInput, CreatePaymentInput, Customer, CustomerPage, DeleteCatalogObjectInput, DeleteCustomerInput, DeleteInvoiceInput, DeletedCatalogObjects, DeletedCustomer, DeletedInvoice, GetCatalogObjectInput, GetCustomerInput, GetInvoiceInput, GetLocationInput, GetOrderInput, GetPaymentInput, GetRefundInput, InventoryCount, InventoryCounts, Invoice, InvoicePage, ListCatalogObjectsInput, ListCustomersInput, ListInvoicesInput, ListLocationsInput, ListPaymentsInput, ListRefundsInput, Location, LocationList, Money, Order, OrderPage, Payment, PaymentPage, PublishInvoiceInput, Refund, RefundPage, RefundPaymentInput, RetrieveInventoryCountInput, SearchCatalogObjectsInput, SearchCustomersInput, SearchOrdersInput, SetInventoryPhysicalCountInput, UpdateCustomerInput, UpdateInvoiceInput, UpdateOrderInput, UpdatePaymentInput, UpsertCatalogObjectInput
from .definitions import CONNECTOR_ID, CANCELED, CANCEL_INVOICE_DEFINITION, CANCEL_PAYMENT_DEFINITION, COMPLETED, COMPLETE_PAYMENT_DEFINITION, CREATED, CREATE_CUSTOMER_DEFINITION, CREATE_INVOICE_DEFINITION, CREATE_ORDER_DEFINITION, CREATE_PAYMENT_DEFINITION, DEFECT, DELETED, DELETE_CATALOG_OBJECT_DEFINITION, DELETE_CUSTOMER_DEFINITION, DELETE_INVOICE_DEFINITION, FOUND, GET_CATALOG_OBJECT_DEFINITION, GET_CUSTOMER_DEFINITION, GET_INVOICE_DEFINITION, GET_LOCATION_DEFINITION, GET_ORDER_DEFINITION, GET_PAYMENT_DEFINITION, GET_REFUND_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CATALOG_OBJECTS_DEFINITION, LIST_CUSTOMERS_DEFINITION, LIST_INVOICES_DEFINITION, LIST_LOCATIONS_DEFINITION, LIST_PAYMENTS_DEFINITION, LIST_REFUNDS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, PUBLISHED, PUBLISH_INVOICE_DEFINITION, RECONCILED, REFUNDED, REFUND_PAYMENT_DEFINITION, RETRIEVE_INVENTORY_COUNT_DEFINITION, SEARCH_CATALOG_OBJECTS_DEFINITION, SEARCH_CUSTOMERS_DEFINITION, SEARCH_ORDERS_DEFINITION, SET_INVENTORY_PHYSICAL_COUNT_DEFINITION, UPDATED, UPDATE_CUSTOMER_DEFINITION, UPDATE_INVOICE_DEFINITION, UPDATE_ORDER_DEFINITION, UPDATE_PAYMENT_DEFINITION, UPSERTED, UPSERT_CATALOG_OBJECT_DEFINITION

def list_payments_listed(value: PaymentPage, failure: Failure | None = None) -> Case[PaymentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_payments_listed, '__module__', "dex_connectors.square.squaremock")

def list_payments_not_found(value: PaymentPage, failure: Failure | None = None) -> Case[PaymentPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_payments_not_found, '__module__', "dex_connectors.square.squaremock")

def list_payments_provider_rejected(value: PaymentPage, failure: Failure | None = None) -> Case[PaymentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_payments_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def list_payments_invalid_response(value: PaymentPage, failure: Failure | None = None) -> Case[PaymentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_payments_invalid_response, '__module__', "dex_connectors.square.squaremock")

def list_payments_defect(value: PaymentPage, failure: Failure | None = None) -> Case[PaymentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_payments_defect, '__module__', "dex_connectors.square.squaremock")

def list_payments_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_payments_retry, '__module__', "dex_connectors.square.squaremock")

def list_payments_default_answer() -> Case[PaymentPage]:
    return Case.branch_result(LISTED, PaymentPage(payments=(Payment(id='pay_101', status='COMPLETED', amount_money=Money(amount=2900, currency='USD')),), cursor=''))

setattr(list_payments_default_answer, '__module__', "dex_connectors.square.squaremock")

def get_payment_found(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_payment_found, '__module__', "dex_connectors.square.squaremock")

def get_payment_not_found(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_payment_not_found, '__module__', "dex_connectors.square.squaremock")

def get_payment_provider_rejected(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_payment_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def get_payment_invalid_response(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_payment_invalid_response, '__module__', "dex_connectors.square.squaremock")

def get_payment_defect(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_payment_defect, '__module__', "dex_connectors.square.squaremock")

def get_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[Payment]:
    return Case.retry(failure, after_seconds)

setattr(get_payment_retry, '__module__', "dex_connectors.square.squaremock")

def get_payment_default_answer() -> Case[Payment]:
    return Case.branch_result(FOUND, Payment(id='pay_101', status='COMPLETED', amount_money=Money(amount=2900, currency='USD')))

setattr(get_payment_default_answer, '__module__', "dex_connectors.square.squaremock")

def create_payment_created(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_payment_created, '__module__', "dex_connectors.square.squaremock")

def create_payment_provider_rejected(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_payment_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def create_payment_invalid_response(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_payment_invalid_response, '__module__', "dex_connectors.square.squaremock")

def create_payment_defect(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_payment_defect, '__module__', "dex_connectors.square.squaremock")

def create_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[Payment]:
    return Case.retry(failure, after_seconds)

setattr(create_payment_retry, '__module__', "dex_connectors.square.squaremock")

def create_payment_default_answer() -> Case[Payment]:
    return Case.branch_result(CREATED, Payment(id='pay_102', status='COMPLETED', amount_money=Money(amount=2900, currency='USD')))

setattr(create_payment_default_answer, '__module__', "dex_connectors.square.squaremock")

def update_payment_updated(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_payment_updated, '__module__', "dex_connectors.square.squaremock")

def update_payment_not_found(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_payment_not_found, '__module__', "dex_connectors.square.squaremock")

def update_payment_provider_rejected(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_payment_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def update_payment_invalid_response(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_payment_invalid_response, '__module__', "dex_connectors.square.squaremock")

def update_payment_defect(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_payment_defect, '__module__', "dex_connectors.square.squaremock")

def update_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[Payment]:
    return Case.retry(failure, after_seconds)

setattr(update_payment_retry, '__module__', "dex_connectors.square.squaremock")

def update_payment_default_answer() -> Case[Payment]:
    return Case.branch_result(UPDATED, Payment(id='pay_101', status='APPROVED', amount_money=Money(amount=3000, currency='USD')))

setattr(update_payment_default_answer, '__module__', "dex_connectors.square.squaremock")

def cancel_payment_canceled(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(CANCELED, value, failure)

setattr(cancel_payment_canceled, '__module__', "dex_connectors.square.squaremock")

def cancel_payment_not_found(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_payment_not_found, '__module__', "dex_connectors.square.squaremock")

def cancel_payment_provider_rejected(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_payment_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def cancel_payment_invalid_response(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_payment_invalid_response, '__module__', "dex_connectors.square.squaremock")

def cancel_payment_defect(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_payment_defect, '__module__', "dex_connectors.square.squaremock")

def cancel_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[Payment]:
    return Case.retry(failure, after_seconds)

setattr(cancel_payment_retry, '__module__', "dex_connectors.square.squaremock")

def cancel_payment_default_answer() -> Case[Payment]:
    return Case.branch_result(CANCELED, Payment(id='pay_101', status='CANCELED', amount_money=Money(amount=2900, currency='USD')))

setattr(cancel_payment_default_answer, '__module__', "dex_connectors.square.squaremock")

def complete_payment_completed(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(COMPLETED, value, failure)

setattr(complete_payment_completed, '__module__', "dex_connectors.square.squaremock")

def complete_payment_not_found(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(complete_payment_not_found, '__module__', "dex_connectors.square.squaremock")

def complete_payment_provider_rejected(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(complete_payment_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def complete_payment_invalid_response(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(complete_payment_invalid_response, '__module__', "dex_connectors.square.squaremock")

def complete_payment_defect(value: Payment, failure: Failure | None = None) -> Case[Payment]:
    return Case.branch_result(DEFECT, value, failure)

setattr(complete_payment_defect, '__module__', "dex_connectors.square.squaremock")

def complete_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[Payment]:
    return Case.retry(failure, after_seconds)

setattr(complete_payment_retry, '__module__', "dex_connectors.square.squaremock")

def complete_payment_default_answer() -> Case[Payment]:
    return Case.branch_result(COMPLETED, Payment(id='pay_101', status='COMPLETED', amount_money=Money(amount=2900, currency='USD')))

setattr(complete_payment_default_answer, '__module__', "dex_connectors.square.squaremock")

def list_refunds_listed(value: RefundPage, failure: Failure | None = None) -> Case[RefundPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_refunds_listed, '__module__', "dex_connectors.square.squaremock")

def list_refunds_not_found(value: RefundPage, failure: Failure | None = None) -> Case[RefundPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_refunds_not_found, '__module__', "dex_connectors.square.squaremock")

def list_refunds_provider_rejected(value: RefundPage, failure: Failure | None = None) -> Case[RefundPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_refunds_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def list_refunds_invalid_response(value: RefundPage, failure: Failure | None = None) -> Case[RefundPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_refunds_invalid_response, '__module__', "dex_connectors.square.squaremock")

def list_refunds_defect(value: RefundPage, failure: Failure | None = None) -> Case[RefundPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_refunds_defect, '__module__', "dex_connectors.square.squaremock")

def list_refunds_retry(failure: Failure, after_seconds: float = 0) -> Case[RefundPage]:
    return Case.retry(failure, after_seconds)

setattr(list_refunds_retry, '__module__', "dex_connectors.square.squaremock")

def list_refunds_default_answer() -> Case[RefundPage]:
    return Case.branch_result(LISTED, RefundPage(refunds=(Refund(id='refund_101', payment_id='pay_101', status='COMPLETED', amount_money=Money(amount=1000, currency='USD')),), cursor=''))

setattr(list_refunds_default_answer, '__module__', "dex_connectors.square.squaremock")

def get_refund_found(value: Refund, failure: Failure | None = None) -> Case[Refund]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_refund_found, '__module__', "dex_connectors.square.squaremock")

def get_refund_not_found(value: Refund, failure: Failure | None = None) -> Case[Refund]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_refund_not_found, '__module__', "dex_connectors.square.squaremock")

def get_refund_provider_rejected(value: Refund, failure: Failure | None = None) -> Case[Refund]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_refund_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def get_refund_invalid_response(value: Refund, failure: Failure | None = None) -> Case[Refund]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_refund_invalid_response, '__module__', "dex_connectors.square.squaremock")

def get_refund_defect(value: Refund, failure: Failure | None = None) -> Case[Refund]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_refund_defect, '__module__', "dex_connectors.square.squaremock")

def get_refund_retry(failure: Failure, after_seconds: float = 0) -> Case[Refund]:
    return Case.retry(failure, after_seconds)

setattr(get_refund_retry, '__module__', "dex_connectors.square.squaremock")

def get_refund_default_answer() -> Case[Refund]:
    return Case.branch_result(FOUND, Refund(id='refund_101', payment_id='pay_101', status='COMPLETED', amount_money=Money(amount=1000, currency='USD')))

setattr(get_refund_default_answer, '__module__', "dex_connectors.square.squaremock")

def refund_payment_refunded(value: Refund, failure: Failure | None = None) -> Case[Refund]:
    return Case.branch_result(REFUNDED, value, failure)

setattr(refund_payment_refunded, '__module__', "dex_connectors.square.squaremock")

def refund_payment_provider_rejected(value: Refund, failure: Failure | None = None) -> Case[Refund]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(refund_payment_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def refund_payment_invalid_response(value: Refund, failure: Failure | None = None) -> Case[Refund]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(refund_payment_invalid_response, '__module__', "dex_connectors.square.squaremock")

def refund_payment_defect(value: Refund, failure: Failure | None = None) -> Case[Refund]:
    return Case.branch_result(DEFECT, value, failure)

setattr(refund_payment_defect, '__module__', "dex_connectors.square.squaremock")

def refund_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[Refund]:
    return Case.retry(failure, after_seconds)

setattr(refund_payment_retry, '__module__', "dex_connectors.square.squaremock")

def refund_payment_default_answer() -> Case[Refund]:
    return Case.branch_result(REFUNDED, Refund(id='refund_101', payment_id='pay_101', status='PENDING', amount_money=Money(amount=1000, currency='USD')))

setattr(refund_payment_default_answer, '__module__', "dex_connectors.square.squaremock")

def list_customers_listed(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_customers_listed, '__module__', "dex_connectors.square.squaremock")

def list_customers_provider_rejected(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_customers_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def list_customers_invalid_response(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_customers_invalid_response, '__module__', "dex_connectors.square.squaremock")

def list_customers_defect(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_customers_defect, '__module__', "dex_connectors.square.squaremock")

def list_customers_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerPage]:
    return Case.retry(failure, after_seconds)

setattr(list_customers_retry, '__module__', "dex_connectors.square.squaremock")

def list_customers_default_answer() -> Case[CustomerPage]:
    return Case.branch_result(LISTED, CustomerPage(customers=(Customer(id='customer_101', given_name='Ada', family_name='Lovelace', email_address='ada@example.com'),), cursor=''))

setattr(list_customers_default_answer, '__module__', "dex_connectors.square.squaremock")

def search_customers_listed(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(search_customers_listed, '__module__', "dex_connectors.square.squaremock")

def search_customers_provider_rejected(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_customers_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def search_customers_invalid_response(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_customers_invalid_response, '__module__', "dex_connectors.square.squaremock")

def search_customers_defect(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_customers_defect, '__module__', "dex_connectors.square.squaremock")

def search_customers_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerPage]:
    return Case.retry(failure, after_seconds)

setattr(search_customers_retry, '__module__', "dex_connectors.square.squaremock")

def search_customers_default_answer() -> Case[CustomerPage]:
    return Case.branch_result(LISTED, CustomerPage(customers=(Customer(id='customer_101', given_name='Ada', family_name='Lovelace', email_address='ada@example.com'),), cursor=''))

setattr(search_customers_default_answer, '__module__', "dex_connectors.square.squaremock")

def get_customer_found(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_customer_found, '__module__', "dex_connectors.square.squaremock")

def get_customer_not_found(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_customer_not_found, '__module__', "dex_connectors.square.squaremock")

def get_customer_provider_rejected(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_customer_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def get_customer_invalid_response(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_customer_invalid_response, '__module__', "dex_connectors.square.squaremock")

def get_customer_defect(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_customer_defect, '__module__', "dex_connectors.square.squaremock")

def get_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[Customer]:
    return Case.retry(failure, after_seconds)

setattr(get_customer_retry, '__module__', "dex_connectors.square.squaremock")

def get_customer_default_answer() -> Case[Customer]:
    return Case.branch_result(FOUND, Customer(id='customer_101', given_name='Ada', family_name='Lovelace', email_address='ada@example.com'))

setattr(get_customer_default_answer, '__module__', "dex_connectors.square.squaremock")

def create_customer_created(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_customer_created, '__module__', "dex_connectors.square.squaremock")

def create_customer_provider_rejected(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_customer_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def create_customer_invalid_response(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_customer_invalid_response, '__module__', "dex_connectors.square.squaremock")

def create_customer_defect(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_customer_defect, '__module__', "dex_connectors.square.squaremock")

def create_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[Customer]:
    return Case.retry(failure, after_seconds)

setattr(create_customer_retry, '__module__', "dex_connectors.square.squaremock")

def create_customer_default_answer() -> Case[Customer]:
    return Case.branch_result(CREATED, Customer(id='customer_101', given_name='Ada', family_name='Lovelace', email_address='ada@example.com'))

setattr(create_customer_default_answer, '__module__', "dex_connectors.square.squaremock")

def update_customer_updated(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_customer_updated, '__module__', "dex_connectors.square.squaremock")

def update_customer_not_found(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_customer_not_found, '__module__', "dex_connectors.square.squaremock")

def update_customer_provider_rejected(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_customer_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def update_customer_invalid_response(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_customer_invalid_response, '__module__', "dex_connectors.square.squaremock")

def update_customer_defect(value: Customer, failure: Failure | None = None) -> Case[Customer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_customer_defect, '__module__', "dex_connectors.square.squaremock")

def update_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[Customer]:
    return Case.retry(failure, after_seconds)

setattr(update_customer_retry, '__module__', "dex_connectors.square.squaremock")

def update_customer_default_answer() -> Case[Customer]:
    return Case.branch_result(UPDATED, Customer(id='customer_101', given_name='Ada', family_name='Lovelace', email_address='ada@example.com'))

setattr(update_customer_default_answer, '__module__', "dex_connectors.square.squaremock")

def delete_customer_deleted(value: DeletedCustomer, failure: Failure | None = None) -> Case[DeletedCustomer]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_customer_deleted, '__module__', "dex_connectors.square.squaremock")

def delete_customer_not_found(value: DeletedCustomer, failure: Failure | None = None) -> Case[DeletedCustomer]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_customer_not_found, '__module__', "dex_connectors.square.squaremock")

def delete_customer_provider_rejected(value: DeletedCustomer, failure: Failure | None = None) -> Case[DeletedCustomer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_customer_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def delete_customer_defect(value: DeletedCustomer, failure: Failure | None = None) -> Case[DeletedCustomer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_customer_defect, '__module__', "dex_connectors.square.squaremock")

def delete_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedCustomer]:
    return Case.retry(failure, after_seconds)

setattr(delete_customer_retry, '__module__', "dex_connectors.square.squaremock")

def delete_customer_default_answer() -> Case[DeletedCustomer]:
    return Case.branch_result(DELETED, DeletedCustomer(customer_id='customer_101'))

setattr(delete_customer_default_answer, '__module__', "dex_connectors.square.squaremock")

def search_orders_listed(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(search_orders_listed, '__module__', "dex_connectors.square.squaremock")

def search_orders_provider_rejected(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_orders_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def search_orders_invalid_response(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_orders_invalid_response, '__module__', "dex_connectors.square.squaremock")

def search_orders_defect(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_orders_defect, '__module__', "dex_connectors.square.squaremock")

def search_orders_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderPage]:
    return Case.retry(failure, after_seconds)

setattr(search_orders_retry, '__module__', "dex_connectors.square.squaremock")

def search_orders_default_answer() -> Case[OrderPage]:
    return Case.branch_result(LISTED, OrderPage(orders=(Order(id='order_101', location_id='loc_101', state='OPEN', version=1),), cursor=''))

setattr(search_orders_default_answer, '__module__', "dex_connectors.square.squaremock")

def get_order_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_order_found, '__module__', "dex_connectors.square.squaremock")

def get_order_not_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_order_not_found, '__module__', "dex_connectors.square.squaremock")

def get_order_provider_rejected(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_order_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def get_order_invalid_response(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_order_invalid_response, '__module__', "dex_connectors.square.squaremock")

def get_order_defect(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_order_defect, '__module__', "dex_connectors.square.squaremock")

def get_order_retry(failure: Failure, after_seconds: float = 0) -> Case[Order]:
    return Case.retry(failure, after_seconds)

setattr(get_order_retry, '__module__', "dex_connectors.square.squaremock")

def get_order_default_answer() -> Case[Order]:
    return Case.branch_result(FOUND, Order(id='order_101', location_id='loc_101', state='OPEN', version=1))

setattr(get_order_default_answer, '__module__', "dex_connectors.square.squaremock")

def create_order_created(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_order_created, '__module__', "dex_connectors.square.squaremock")

def create_order_provider_rejected(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_order_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def create_order_invalid_response(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_order_invalid_response, '__module__', "dex_connectors.square.squaremock")

def create_order_defect(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_order_defect, '__module__', "dex_connectors.square.squaremock")

def create_order_retry(failure: Failure, after_seconds: float = 0) -> Case[Order]:
    return Case.retry(failure, after_seconds)

setattr(create_order_retry, '__module__', "dex_connectors.square.squaremock")

def create_order_default_answer() -> Case[Order]:
    return Case.branch_result(CREATED, Order(id='order_101', location_id='loc_101', state='OPEN', version=1))

setattr(create_order_default_answer, '__module__', "dex_connectors.square.squaremock")

def update_order_updated(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_order_updated, '__module__', "dex_connectors.square.squaremock")

def update_order_not_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_order_not_found, '__module__', "dex_connectors.square.squaremock")

def update_order_provider_rejected(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_order_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def update_order_invalid_response(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_order_invalid_response, '__module__', "dex_connectors.square.squaremock")

def update_order_defect(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_order_defect, '__module__', "dex_connectors.square.squaremock")

def update_order_retry(failure: Failure, after_seconds: float = 0) -> Case[Order]:
    return Case.retry(failure, after_seconds)

setattr(update_order_retry, '__module__', "dex_connectors.square.squaremock")

def update_order_default_answer() -> Case[Order]:
    return Case.branch_result(UPDATED, Order(id='order_101', location_id='loc_101', state='OPEN', version=1))

setattr(update_order_default_answer, '__module__', "dex_connectors.square.squaremock")

def list_catalog_objects_listed(value: CatalogPage, failure: Failure | None = None) -> Case[CatalogPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_catalog_objects_listed, '__module__', "dex_connectors.square.squaremock")

def list_catalog_objects_provider_rejected(value: CatalogPage, failure: Failure | None = None) -> Case[CatalogPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_catalog_objects_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def list_catalog_objects_invalid_response(value: CatalogPage, failure: Failure | None = None) -> Case[CatalogPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_catalog_objects_invalid_response, '__module__', "dex_connectors.square.squaremock")

def list_catalog_objects_defect(value: CatalogPage, failure: Failure | None = None) -> Case[CatalogPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_catalog_objects_defect, '__module__', "dex_connectors.square.squaremock")

def list_catalog_objects_retry(failure: Failure, after_seconds: float = 0) -> Case[CatalogPage]:
    return Case.retry(failure, after_seconds)

setattr(list_catalog_objects_retry, '__module__', "dex_connectors.square.squaremock")

def list_catalog_objects_default_answer() -> Case[CatalogPage]:
    return Case.branch_result(LISTED, CatalogPage(objects=({'id': 'item_101', 'type': 'ITEM', 'version': 1, 'item_data': {'name': 'Coffee'}},), cursor=''))

setattr(list_catalog_objects_default_answer, '__module__', "dex_connectors.square.squaremock")

def search_catalog_objects_listed(value: CatalogPage, failure: Failure | None = None) -> Case[CatalogPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(search_catalog_objects_listed, '__module__', "dex_connectors.square.squaremock")

def search_catalog_objects_provider_rejected(value: CatalogPage, failure: Failure | None = None) -> Case[CatalogPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_catalog_objects_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def search_catalog_objects_invalid_response(value: CatalogPage, failure: Failure | None = None) -> Case[CatalogPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_catalog_objects_invalid_response, '__module__', "dex_connectors.square.squaremock")

def search_catalog_objects_defect(value: CatalogPage, failure: Failure | None = None) -> Case[CatalogPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_catalog_objects_defect, '__module__', "dex_connectors.square.squaremock")

def search_catalog_objects_retry(failure: Failure, after_seconds: float = 0) -> Case[CatalogPage]:
    return Case.retry(failure, after_seconds)

setattr(search_catalog_objects_retry, '__module__', "dex_connectors.square.squaremock")

def search_catalog_objects_default_answer() -> Case[CatalogPage]:
    return Case.branch_result(LISTED, CatalogPage(objects=({'id': 'item_101', 'type': 'ITEM', 'version': 1, 'item_data': {'name': 'Coffee'}},), cursor=''))

setattr(search_catalog_objects_default_answer, '__module__', "dex_connectors.square.squaremock")

def get_catalog_object_found(value: CatalogObject, failure: Failure | None = None) -> Case[CatalogObject]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_catalog_object_found, '__module__', "dex_connectors.square.squaremock")

def get_catalog_object_not_found(value: CatalogObject, failure: Failure | None = None) -> Case[CatalogObject]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_catalog_object_not_found, '__module__', "dex_connectors.square.squaremock")

def get_catalog_object_provider_rejected(value: CatalogObject, failure: Failure | None = None) -> Case[CatalogObject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_catalog_object_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def get_catalog_object_invalid_response(value: CatalogObject, failure: Failure | None = None) -> Case[CatalogObject]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_catalog_object_invalid_response, '__module__', "dex_connectors.square.squaremock")

def get_catalog_object_defect(value: CatalogObject, failure: Failure | None = None) -> Case[CatalogObject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_catalog_object_defect, '__module__', "dex_connectors.square.squaremock")

def get_catalog_object_retry(failure: Failure, after_seconds: float = 0) -> Case[CatalogObject]:
    return Case.retry(failure, after_seconds)

setattr(get_catalog_object_retry, '__module__', "dex_connectors.square.squaremock")

def get_catalog_object_default_answer() -> Case[CatalogObject]:
    return Case.branch_result(FOUND, CatalogObject(object={'id': 'item_101', 'type': 'ITEM', 'version': 1, 'item_data': {'name': 'Coffee'}}))

setattr(get_catalog_object_default_answer, '__module__', "dex_connectors.square.squaremock")

def upsert_catalog_object_upserted(value: CatalogObject, failure: Failure | None = None) -> Case[CatalogObject]:
    return Case.branch_result(UPSERTED, value, failure)

setattr(upsert_catalog_object_upserted, '__module__', "dex_connectors.square.squaremock")

def upsert_catalog_object_provider_rejected(value: CatalogObject, failure: Failure | None = None) -> Case[CatalogObject]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upsert_catalog_object_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def upsert_catalog_object_invalid_response(value: CatalogObject, failure: Failure | None = None) -> Case[CatalogObject]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upsert_catalog_object_invalid_response, '__module__', "dex_connectors.square.squaremock")

def upsert_catalog_object_defect(value: CatalogObject, failure: Failure | None = None) -> Case[CatalogObject]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upsert_catalog_object_defect, '__module__', "dex_connectors.square.squaremock")

def upsert_catalog_object_retry(failure: Failure, after_seconds: float = 0) -> Case[CatalogObject]:
    return Case.retry(failure, after_seconds)

setattr(upsert_catalog_object_retry, '__module__', "dex_connectors.square.squaremock")

def upsert_catalog_object_default_answer() -> Case[CatalogObject]:
    return Case.branch_result(UPSERTED, CatalogObject(object={'id': 'item_101', 'type': 'ITEM', 'version': 1, 'item_data': {'name': 'Coffee'}}))

setattr(upsert_catalog_object_default_answer, '__module__', "dex_connectors.square.squaremock")

def delete_catalog_object_deleted(value: DeletedCatalogObjects, failure: Failure | None = None) -> Case[DeletedCatalogObjects]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_catalog_object_deleted, '__module__', "dex_connectors.square.squaremock")

def delete_catalog_object_not_found(value: DeletedCatalogObjects, failure: Failure | None = None) -> Case[DeletedCatalogObjects]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_catalog_object_not_found, '__module__', "dex_connectors.square.squaremock")

def delete_catalog_object_provider_rejected(value: DeletedCatalogObjects, failure: Failure | None = None) -> Case[DeletedCatalogObjects]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_catalog_object_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def delete_catalog_object_invalid_response(value: DeletedCatalogObjects, failure: Failure | None = None) -> Case[DeletedCatalogObjects]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_catalog_object_invalid_response, '__module__', "dex_connectors.square.squaremock")

def delete_catalog_object_defect(value: DeletedCatalogObjects, failure: Failure | None = None) -> Case[DeletedCatalogObjects]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_catalog_object_defect, '__module__', "dex_connectors.square.squaremock")

def delete_catalog_object_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedCatalogObjects]:
    return Case.retry(failure, after_seconds)

setattr(delete_catalog_object_retry, '__module__', "dex_connectors.square.squaremock")

def delete_catalog_object_default_answer() -> Case[DeletedCatalogObjects]:
    return Case.branch_result(DELETED, DeletedCatalogObjects(deleted_object_ids=('item_101',)))

setattr(delete_catalog_object_default_answer, '__module__', "dex_connectors.square.squaremock")

def retrieve_inventory_count_found(value: InventoryCounts, failure: Failure | None = None) -> Case[InventoryCounts]:
    return Case.branch_result(FOUND, value, failure)

setattr(retrieve_inventory_count_found, '__module__', "dex_connectors.square.squaremock")

def retrieve_inventory_count_not_found(value: InventoryCounts, failure: Failure | None = None) -> Case[InventoryCounts]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(retrieve_inventory_count_not_found, '__module__', "dex_connectors.square.squaremock")

def retrieve_inventory_count_provider_rejected(value: InventoryCounts, failure: Failure | None = None) -> Case[InventoryCounts]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(retrieve_inventory_count_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def retrieve_inventory_count_invalid_response(value: InventoryCounts, failure: Failure | None = None) -> Case[InventoryCounts]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(retrieve_inventory_count_invalid_response, '__module__', "dex_connectors.square.squaremock")

def retrieve_inventory_count_defect(value: InventoryCounts, failure: Failure | None = None) -> Case[InventoryCounts]:
    return Case.branch_result(DEFECT, value, failure)

setattr(retrieve_inventory_count_defect, '__module__', "dex_connectors.square.squaremock")

def retrieve_inventory_count_retry(failure: Failure, after_seconds: float = 0) -> Case[InventoryCounts]:
    return Case.retry(failure, after_seconds)

setattr(retrieve_inventory_count_retry, '__module__', "dex_connectors.square.squaremock")

def retrieve_inventory_count_default_answer() -> Case[InventoryCounts]:
    return Case.branch_result(FOUND, InventoryCounts(counts=(InventoryCount(catalog_object_id='variation_101', location_id='loc_101', state='IN_STOCK', quantity='5'),), cursor=''))

setattr(retrieve_inventory_count_default_answer, '__module__', "dex_connectors.square.squaremock")

def list_invoices_listed(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_invoices_listed, '__module__', "dex_connectors.square.squaremock")

def list_invoices_provider_rejected(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_invoices_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def list_invoices_invalid_response(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_invoices_invalid_response, '__module__', "dex_connectors.square.squaremock")

def list_invoices_defect(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_invoices_defect, '__module__', "dex_connectors.square.squaremock")

def list_invoices_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoicePage]:
    return Case.retry(failure, after_seconds)

setattr(list_invoices_retry, '__module__', "dex_connectors.square.squaremock")

def list_invoices_default_answer() -> Case[InvoicePage]:
    return Case.branch_result(LISTED, InvoicePage(invoices=({'id': 'invoice_101', 'version': 0, 'order_id': 'order_101', 'location_id': 'loc_101', 'status': 'DRAFT'},), cursor=''))

setattr(list_invoices_default_answer, '__module__', "dex_connectors.square.squaremock")

def get_invoice_found(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_invoice_found, '__module__', "dex_connectors.square.squaremock")

def get_invoice_not_found(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_invoice_not_found, '__module__', "dex_connectors.square.squaremock")

def get_invoice_provider_rejected(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_invoice_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def get_invoice_invalid_response(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_invoice_invalid_response, '__module__', "dex_connectors.square.squaremock")

def get_invoice_defect(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_invoice_defect, '__module__', "dex_connectors.square.squaremock")

def get_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[Invoice]:
    return Case.retry(failure, after_seconds)

setattr(get_invoice_retry, '__module__', "dex_connectors.square.squaremock")

def get_invoice_default_answer() -> Case[Invoice]:
    return Case.branch_result(FOUND, Invoice(invoice={'id': 'invoice_101', 'version': 0, 'order_id': 'order_101', 'location_id': 'loc_101', 'status': 'DRAFT'}))

setattr(get_invoice_default_answer, '__module__', "dex_connectors.square.squaremock")

def create_invoice_created(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_invoice_created, '__module__', "dex_connectors.square.squaremock")

def create_invoice_provider_rejected(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_invoice_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def create_invoice_invalid_response(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_invoice_invalid_response, '__module__', "dex_connectors.square.squaremock")

def create_invoice_defect(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_invoice_defect, '__module__', "dex_connectors.square.squaremock")

def create_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[Invoice]:
    return Case.retry(failure, after_seconds)

setattr(create_invoice_retry, '__module__', "dex_connectors.square.squaremock")

def create_invoice_default_answer() -> Case[Invoice]:
    return Case.branch_result(CREATED, Invoice(invoice={'id': 'invoice_101', 'version': 0, 'order_id': 'order_101', 'location_id': 'loc_101', 'status': 'DRAFT'}))

setattr(create_invoice_default_answer, '__module__', "dex_connectors.square.squaremock")

def update_invoice_updated(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_invoice_updated, '__module__', "dex_connectors.square.squaremock")

def update_invoice_provider_rejected(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_invoice_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def update_invoice_invalid_response(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_invoice_invalid_response, '__module__', "dex_connectors.square.squaremock")

def update_invoice_defect(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_invoice_defect, '__module__', "dex_connectors.square.squaremock")

def update_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[Invoice]:
    return Case.retry(failure, after_seconds)

setattr(update_invoice_retry, '__module__', "dex_connectors.square.squaremock")

def update_invoice_default_answer() -> Case[Invoice]:
    return Case.branch_result(UPDATED, Invoice(invoice={'id': 'invoice_101', 'version': 0, 'order_id': 'order_101', 'location_id': 'loc_101', 'status': 'DRAFT'}))

setattr(update_invoice_default_answer, '__module__', "dex_connectors.square.squaremock")

def publish_invoice_published(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(PUBLISHED, value, failure)

setattr(publish_invoice_published, '__module__', "dex_connectors.square.squaremock")

def publish_invoice_provider_rejected(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(publish_invoice_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def publish_invoice_invalid_response(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(publish_invoice_invalid_response, '__module__', "dex_connectors.square.squaremock")

def publish_invoice_defect(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(publish_invoice_defect, '__module__', "dex_connectors.square.squaremock")

def publish_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[Invoice]:
    return Case.retry(failure, after_seconds)

setattr(publish_invoice_retry, '__module__', "dex_connectors.square.squaremock")

def publish_invoice_default_answer() -> Case[Invoice]:
    return Case.branch_result(PUBLISHED, Invoice(invoice={'id': 'invoice_101', 'version': 0, 'order_id': 'order_101', 'location_id': 'loc_101', 'status': 'DRAFT'}))

setattr(publish_invoice_default_answer, '__module__', "dex_connectors.square.squaremock")

def cancel_invoice_canceled(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(CANCELED, value, failure)

setattr(cancel_invoice_canceled, '__module__', "dex_connectors.square.squaremock")

def cancel_invoice_provider_rejected(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_invoice_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def cancel_invoice_invalid_response(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_invoice_invalid_response, '__module__', "dex_connectors.square.squaremock")

def cancel_invoice_defect(value: Invoice, failure: Failure | None = None) -> Case[Invoice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_invoice_defect, '__module__', "dex_connectors.square.squaremock")

def cancel_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[Invoice]:
    return Case.retry(failure, after_seconds)

setattr(cancel_invoice_retry, '__module__', "dex_connectors.square.squaremock")

def cancel_invoice_default_answer() -> Case[Invoice]:
    return Case.branch_result(CANCELED, Invoice(invoice={'id': 'invoice_101', 'version': 0, 'order_id': 'order_101', 'location_id': 'loc_101', 'status': 'DRAFT'}))

setattr(cancel_invoice_default_answer, '__module__', "dex_connectors.square.squaremock")

def delete_invoice_deleted(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_invoice_deleted, '__module__', "dex_connectors.square.squaremock")

def delete_invoice_not_found(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_invoice_not_found, '__module__', "dex_connectors.square.squaremock")

def delete_invoice_provider_rejected(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_invoice_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def delete_invoice_invalid_response(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_invoice_invalid_response, '__module__', "dex_connectors.square.squaremock")

def delete_invoice_defect(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_invoice_defect, '__module__', "dex_connectors.square.squaremock")

def delete_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedInvoice]:
    return Case.retry(failure, after_seconds)

setattr(delete_invoice_retry, '__module__', "dex_connectors.square.squaremock")

def delete_invoice_default_answer() -> Case[DeletedInvoice]:
    return Case.branch_result(DELETED, DeletedInvoice(invoice_id='invoice_101'))

setattr(delete_invoice_default_answer, '__module__', "dex_connectors.square.squaremock")

def set_inventory_physical_count_reconciled(value: InventoryCounts, failure: Failure | None = None) -> Case[InventoryCounts]:
    return Case.branch_result(RECONCILED, value, failure)

setattr(set_inventory_physical_count_reconciled, '__module__', "dex_connectors.square.squaremock")

def set_inventory_physical_count_provider_rejected(value: InventoryCounts, failure: Failure | None = None) -> Case[InventoryCounts]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(set_inventory_physical_count_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def set_inventory_physical_count_invalid_response(value: InventoryCounts, failure: Failure | None = None) -> Case[InventoryCounts]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(set_inventory_physical_count_invalid_response, '__module__', "dex_connectors.square.squaremock")

def set_inventory_physical_count_defect(value: InventoryCounts, failure: Failure | None = None) -> Case[InventoryCounts]:
    return Case.branch_result(DEFECT, value, failure)

setattr(set_inventory_physical_count_defect, '__module__', "dex_connectors.square.squaremock")

def set_inventory_physical_count_retry(failure: Failure, after_seconds: float = 0) -> Case[InventoryCounts]:
    return Case.retry(failure, after_seconds)

setattr(set_inventory_physical_count_retry, '__module__', "dex_connectors.square.squaremock")

def set_inventory_physical_count_default_answer() -> Case[InventoryCounts]:
    return Case.branch_result(RECONCILED, InventoryCounts(counts=(InventoryCount(catalog_object_id='variation_101', location_id='loc_101', state='IN_STOCK', quantity='5'),), cursor=''))

setattr(set_inventory_physical_count_default_answer, '__module__', "dex_connectors.square.squaremock")

def list_locations_listed(value: LocationList, failure: Failure | None = None) -> Case[LocationList]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_locations_listed, '__module__', "dex_connectors.square.squaremock")

def list_locations_provider_rejected(value: LocationList, failure: Failure | None = None) -> Case[LocationList]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_locations_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def list_locations_invalid_response(value: LocationList, failure: Failure | None = None) -> Case[LocationList]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_locations_invalid_response, '__module__', "dex_connectors.square.squaremock")

def list_locations_defect(value: LocationList, failure: Failure | None = None) -> Case[LocationList]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_locations_defect, '__module__', "dex_connectors.square.squaremock")

def list_locations_retry(failure: Failure, after_seconds: float = 0) -> Case[LocationList]:
    return Case.retry(failure, after_seconds)

setattr(list_locations_retry, '__module__', "dex_connectors.square.squaremock")

def list_locations_default_answer() -> Case[LocationList]:
    return Case.branch_result(LISTED, LocationList(locations=({'id': 'loc_101', 'name': 'Main', 'status': 'ACTIVE', 'currency': 'USD'},)))

setattr(list_locations_default_answer, '__module__', "dex_connectors.square.squaremock")

def get_location_found(value: Location, failure: Failure | None = None) -> Case[Location]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_location_found, '__module__', "dex_connectors.square.squaremock")

def get_location_not_found(value: Location, failure: Failure | None = None) -> Case[Location]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_location_not_found, '__module__', "dex_connectors.square.squaremock")

def get_location_provider_rejected(value: Location, failure: Failure | None = None) -> Case[Location]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_location_provider_rejected, '__module__', "dex_connectors.square.squaremock")

def get_location_invalid_response(value: Location, failure: Failure | None = None) -> Case[Location]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_location_invalid_response, '__module__', "dex_connectors.square.squaremock")

def get_location_defect(value: Location, failure: Failure | None = None) -> Case[Location]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_location_defect, '__module__', "dex_connectors.square.squaremock")

def get_location_retry(failure: Failure, after_seconds: float = 0) -> Case[Location]:
    return Case.retry(failure, after_seconds)

setattr(get_location_retry, '__module__', "dex_connectors.square.squaremock")

def get_location_default_answer() -> Case[Location]:
    return Case.branch_result(FOUND, Location(location={'id': 'loc_101', 'name': 'Main', 'status': 'ACTIVE', 'currency': 'USD'}))

setattr(get_location_default_answer, '__module__', "dex_connectors.square.squaremock")


class Mock:

    def __init__(self, connection_name: str = "square") -> None:
        self.list_payments_script: Query[ListPaymentsInput, PaymentPage] = Query(LIST_PAYMENTS_DEFINITION)
        self.list_payments_script.default(list_payments_default_answer())
        self.get_payment_script: Query[GetPaymentInput, Payment] = Query(GET_PAYMENT_DEFINITION)
        self.get_payment_script.default(get_payment_default_answer())
        self.create_payment_script: Mutation[CreatePaymentInput, Payment] = Mutation(CREATE_PAYMENT_DEFINITION)
        self.create_payment_script.default(create_payment_default_answer())
        self.update_payment_script: Mutation[UpdatePaymentInput, Payment] = Mutation(UPDATE_PAYMENT_DEFINITION)
        self.update_payment_script.default(update_payment_default_answer())
        self.cancel_payment_script: Mutation[CancelPaymentInput, Payment] = Mutation(CANCEL_PAYMENT_DEFINITION)
        self.cancel_payment_script.default(cancel_payment_default_answer())
        self.complete_payment_script: Mutation[CompletePaymentInput, Payment] = Mutation(COMPLETE_PAYMENT_DEFINITION)
        self.complete_payment_script.default(complete_payment_default_answer())
        self.list_refunds_script: Query[ListRefundsInput, RefundPage] = Query(LIST_REFUNDS_DEFINITION)
        self.list_refunds_script.default(list_refunds_default_answer())
        self.get_refund_script: Query[GetRefundInput, Refund] = Query(GET_REFUND_DEFINITION)
        self.get_refund_script.default(get_refund_default_answer())
        self.refund_payment_script: Mutation[RefundPaymentInput, Refund] = Mutation(REFUND_PAYMENT_DEFINITION)
        self.refund_payment_script.default(refund_payment_default_answer())
        self.list_customers_script: Query[ListCustomersInput, CustomerPage] = Query(LIST_CUSTOMERS_DEFINITION)
        self.list_customers_script.default(list_customers_default_answer())
        self.search_customers_script: Query[SearchCustomersInput, CustomerPage] = Query(SEARCH_CUSTOMERS_DEFINITION)
        self.search_customers_script.default(search_customers_default_answer())
        self.get_customer_script: Query[GetCustomerInput, Customer] = Query(GET_CUSTOMER_DEFINITION)
        self.get_customer_script.default(get_customer_default_answer())
        self.create_customer_script: Mutation[CreateCustomerInput, Customer] = Mutation(CREATE_CUSTOMER_DEFINITION)
        self.create_customer_script.default(create_customer_default_answer())
        self.update_customer_script: Mutation[UpdateCustomerInput, Customer] = Mutation(UPDATE_CUSTOMER_DEFINITION)
        self.update_customer_script.default(update_customer_default_answer())
        self.delete_customer_script: Mutation[DeleteCustomerInput, DeletedCustomer] = Mutation(DELETE_CUSTOMER_DEFINITION)
        self.delete_customer_script.default(delete_customer_default_answer())
        self.search_orders_script: Query[SearchOrdersInput, OrderPage] = Query(SEARCH_ORDERS_DEFINITION)
        self.search_orders_script.default(search_orders_default_answer())
        self.get_order_script: Query[GetOrderInput, Order] = Query(GET_ORDER_DEFINITION)
        self.get_order_script.default(get_order_default_answer())
        self.create_order_script: Mutation[CreateOrderInput, Order] = Mutation(CREATE_ORDER_DEFINITION)
        self.create_order_script.default(create_order_default_answer())
        self.update_order_script: Mutation[UpdateOrderInput, Order] = Mutation(UPDATE_ORDER_DEFINITION)
        self.update_order_script.default(update_order_default_answer())
        self.list_catalog_objects_script: Query[ListCatalogObjectsInput, CatalogPage] = Query(LIST_CATALOG_OBJECTS_DEFINITION)
        self.list_catalog_objects_script.default(list_catalog_objects_default_answer())
        self.search_catalog_objects_script: Query[SearchCatalogObjectsInput, CatalogPage] = Query(SEARCH_CATALOG_OBJECTS_DEFINITION)
        self.search_catalog_objects_script.default(search_catalog_objects_default_answer())
        self.get_catalog_object_script: Query[GetCatalogObjectInput, CatalogObject] = Query(GET_CATALOG_OBJECT_DEFINITION)
        self.get_catalog_object_script.default(get_catalog_object_default_answer())
        self.upsert_catalog_object_script: Mutation[UpsertCatalogObjectInput, CatalogObject] = Mutation(UPSERT_CATALOG_OBJECT_DEFINITION)
        self.upsert_catalog_object_script.default(upsert_catalog_object_default_answer())
        self.delete_catalog_object_script: Mutation[DeleteCatalogObjectInput, DeletedCatalogObjects] = Mutation(DELETE_CATALOG_OBJECT_DEFINITION)
        self.delete_catalog_object_script.default(delete_catalog_object_default_answer())
        self.retrieve_inventory_count_script: Query[RetrieveInventoryCountInput, InventoryCounts] = Query(RETRIEVE_INVENTORY_COUNT_DEFINITION)
        self.retrieve_inventory_count_script.default(retrieve_inventory_count_default_answer())
        self.list_invoices_script: Query[ListInvoicesInput, InvoicePage] = Query(LIST_INVOICES_DEFINITION)
        self.list_invoices_script.default(list_invoices_default_answer())
        self.get_invoice_script: Query[GetInvoiceInput, Invoice] = Query(GET_INVOICE_DEFINITION)
        self.get_invoice_script.default(get_invoice_default_answer())
        self.create_invoice_script: Mutation[CreateInvoiceInput, Invoice] = Mutation(CREATE_INVOICE_DEFINITION)
        self.create_invoice_script.default(create_invoice_default_answer())
        self.update_invoice_script: Mutation[UpdateInvoiceInput, Invoice] = Mutation(UPDATE_INVOICE_DEFINITION)
        self.update_invoice_script.default(update_invoice_default_answer())
        self.publish_invoice_script: Mutation[PublishInvoiceInput, Invoice] = Mutation(PUBLISH_INVOICE_DEFINITION)
        self.publish_invoice_script.default(publish_invoice_default_answer())
        self.cancel_invoice_script: Mutation[CancelInvoiceInput, Invoice] = Mutation(CANCEL_INVOICE_DEFINITION)
        self.cancel_invoice_script.default(cancel_invoice_default_answer())
        self.delete_invoice_script: Mutation[DeleteInvoiceInput, DeletedInvoice] = Mutation(DELETE_INVOICE_DEFINITION)
        self.delete_invoice_script.default(delete_invoice_default_answer())
        self.set_inventory_physical_count_script: Mutation[SetInventoryPhysicalCountInput, InventoryCounts] = Mutation(SET_INVENTORY_PHYSICAL_COUNT_DEFINITION)
        self.set_inventory_physical_count_script.default(set_inventory_physical_count_default_answer())
        self.list_locations_script: Query[ListLocationsInput, LocationList] = Query(LIST_LOCATIONS_DEFINITION)
        self.list_locations_script.default(list_locations_default_answer())
        self.get_location_script: Query[GetLocationInput, Location] = Query(GET_LOCATION_DEFINITION)
        self.get_location_script.default(get_location_default_answer())
        self._connection = new_connection_with_operations(
            list_payments=self.list_payments_script,
            get_payment=self.get_payment_script,
            create_payment=self.create_payment_script,
            update_payment=self.update_payment_script,
            cancel_payment=self.cancel_payment_script,
            complete_payment=self.complete_payment_script,
            list_refunds=self.list_refunds_script,
            get_refund=self.get_refund_script,
            refund_payment=self.refund_payment_script,
            list_customers=self.list_customers_script,
            search_customers=self.search_customers_script,
            get_customer=self.get_customer_script,
            create_customer=self.create_customer_script,
            update_customer=self.update_customer_script,
            delete_customer=self.delete_customer_script,
            search_orders=self.search_orders_script,
            get_order=self.get_order_script,
            create_order=self.create_order_script,
            update_order=self.update_order_script,
            list_catalog_objects=self.list_catalog_objects_script,
            search_catalog_objects=self.search_catalog_objects_script,
            get_catalog_object=self.get_catalog_object_script,
            upsert_catalog_object=self.upsert_catalog_object_script,
            delete_catalog_object=self.delete_catalog_object_script,
            retrieve_inventory_count=self.retrieve_inventory_count_script,
            list_invoices=self.list_invoices_script,
            get_invoice=self.get_invoice_script,
            create_invoice=self.create_invoice_script,
            update_invoice=self.update_invoice_script,
            publish_invoice=self.publish_invoice_script,
            cancel_invoice=self.cancel_invoice_script,
            delete_invoice=self.delete_invoice_script,
            set_inventory_physical_count=self.set_inventory_physical_count_script,
            list_locations=self.list_locations_script,
            get_location=self.get_location_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.square.squaremock")

__all__ = [
    "Mock",
    "list_payments_listed",
    "list_payments_not_found",
    "list_payments_provider_rejected",
    "list_payments_invalid_response",
    "list_payments_defect",
    "list_payments_retry",
    "list_payments_default_answer",
    "get_payment_found",
    "get_payment_not_found",
    "get_payment_provider_rejected",
    "get_payment_invalid_response",
    "get_payment_defect",
    "get_payment_retry",
    "get_payment_default_answer",
    "create_payment_created",
    "create_payment_provider_rejected",
    "create_payment_invalid_response",
    "create_payment_defect",
    "create_payment_retry",
    "create_payment_default_answer",
    "update_payment_updated",
    "update_payment_not_found",
    "update_payment_provider_rejected",
    "update_payment_invalid_response",
    "update_payment_defect",
    "update_payment_retry",
    "update_payment_default_answer",
    "cancel_payment_canceled",
    "cancel_payment_not_found",
    "cancel_payment_provider_rejected",
    "cancel_payment_invalid_response",
    "cancel_payment_defect",
    "cancel_payment_retry",
    "cancel_payment_default_answer",
    "complete_payment_completed",
    "complete_payment_not_found",
    "complete_payment_provider_rejected",
    "complete_payment_invalid_response",
    "complete_payment_defect",
    "complete_payment_retry",
    "complete_payment_default_answer",
    "list_refunds_listed",
    "list_refunds_not_found",
    "list_refunds_provider_rejected",
    "list_refunds_invalid_response",
    "list_refunds_defect",
    "list_refunds_retry",
    "list_refunds_default_answer",
    "get_refund_found",
    "get_refund_not_found",
    "get_refund_provider_rejected",
    "get_refund_invalid_response",
    "get_refund_defect",
    "get_refund_retry",
    "get_refund_default_answer",
    "refund_payment_refunded",
    "refund_payment_provider_rejected",
    "refund_payment_invalid_response",
    "refund_payment_defect",
    "refund_payment_retry",
    "refund_payment_default_answer",
    "list_customers_listed",
    "list_customers_provider_rejected",
    "list_customers_invalid_response",
    "list_customers_defect",
    "list_customers_retry",
    "list_customers_default_answer",
    "search_customers_listed",
    "search_customers_provider_rejected",
    "search_customers_invalid_response",
    "search_customers_defect",
    "search_customers_retry",
    "search_customers_default_answer",
    "get_customer_found",
    "get_customer_not_found",
    "get_customer_provider_rejected",
    "get_customer_invalid_response",
    "get_customer_defect",
    "get_customer_retry",
    "get_customer_default_answer",
    "create_customer_created",
    "create_customer_provider_rejected",
    "create_customer_invalid_response",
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
    "delete_customer_defect",
    "delete_customer_retry",
    "delete_customer_default_answer",
    "search_orders_listed",
    "search_orders_provider_rejected",
    "search_orders_invalid_response",
    "search_orders_defect",
    "search_orders_retry",
    "search_orders_default_answer",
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
    "list_catalog_objects_listed",
    "list_catalog_objects_provider_rejected",
    "list_catalog_objects_invalid_response",
    "list_catalog_objects_defect",
    "list_catalog_objects_retry",
    "list_catalog_objects_default_answer",
    "search_catalog_objects_listed",
    "search_catalog_objects_provider_rejected",
    "search_catalog_objects_invalid_response",
    "search_catalog_objects_defect",
    "search_catalog_objects_retry",
    "search_catalog_objects_default_answer",
    "get_catalog_object_found",
    "get_catalog_object_not_found",
    "get_catalog_object_provider_rejected",
    "get_catalog_object_invalid_response",
    "get_catalog_object_defect",
    "get_catalog_object_retry",
    "get_catalog_object_default_answer",
    "upsert_catalog_object_upserted",
    "upsert_catalog_object_provider_rejected",
    "upsert_catalog_object_invalid_response",
    "upsert_catalog_object_defect",
    "upsert_catalog_object_retry",
    "upsert_catalog_object_default_answer",
    "delete_catalog_object_deleted",
    "delete_catalog_object_not_found",
    "delete_catalog_object_provider_rejected",
    "delete_catalog_object_invalid_response",
    "delete_catalog_object_defect",
    "delete_catalog_object_retry",
    "delete_catalog_object_default_answer",
    "retrieve_inventory_count_found",
    "retrieve_inventory_count_not_found",
    "retrieve_inventory_count_provider_rejected",
    "retrieve_inventory_count_invalid_response",
    "retrieve_inventory_count_defect",
    "retrieve_inventory_count_retry",
    "retrieve_inventory_count_default_answer",
    "list_invoices_listed",
    "list_invoices_provider_rejected",
    "list_invoices_invalid_response",
    "list_invoices_defect",
    "list_invoices_retry",
    "list_invoices_default_answer",
    "get_invoice_found",
    "get_invoice_not_found",
    "get_invoice_provider_rejected",
    "get_invoice_invalid_response",
    "get_invoice_defect",
    "get_invoice_retry",
    "get_invoice_default_answer",
    "create_invoice_created",
    "create_invoice_provider_rejected",
    "create_invoice_invalid_response",
    "create_invoice_defect",
    "create_invoice_retry",
    "create_invoice_default_answer",
    "update_invoice_updated",
    "update_invoice_provider_rejected",
    "update_invoice_invalid_response",
    "update_invoice_defect",
    "update_invoice_retry",
    "update_invoice_default_answer",
    "publish_invoice_published",
    "publish_invoice_provider_rejected",
    "publish_invoice_invalid_response",
    "publish_invoice_defect",
    "publish_invoice_retry",
    "publish_invoice_default_answer",
    "cancel_invoice_canceled",
    "cancel_invoice_provider_rejected",
    "cancel_invoice_invalid_response",
    "cancel_invoice_defect",
    "cancel_invoice_retry",
    "cancel_invoice_default_answer",
    "delete_invoice_deleted",
    "delete_invoice_not_found",
    "delete_invoice_provider_rejected",
    "delete_invoice_invalid_response",
    "delete_invoice_defect",
    "delete_invoice_retry",
    "delete_invoice_default_answer",
    "set_inventory_physical_count_reconciled",
    "set_inventory_physical_count_provider_rejected",
    "set_inventory_physical_count_invalid_response",
    "set_inventory_physical_count_defect",
    "set_inventory_physical_count_retry",
    "set_inventory_physical_count_default_answer",
    "list_locations_listed",
    "list_locations_provider_rejected",
    "list_locations_invalid_response",
    "list_locations_defect",
    "list_locations_retry",
    "list_locations_default_answer",
    "get_location_found",
    "get_location_not_found",
    "get_location_provider_rejected",
    "get_location_invalid_response",
    "get_location_defect",
    "get_location_retry",
    "get_location_default_answer",
]
