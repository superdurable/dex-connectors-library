# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ApproveInvoiceInput, ArchiveProductInput, CreateCustomerInput, CreateInvoiceInput, CreateProductInput, CustomerPage, CustomerProfile, DeleteCustomerInput, DeleteInvoiceInput, DeletedCustomer, DeletedInvoice, GetCustomerInput, GetInvoiceInput, GetProductInput, InvoicePage, InvoiceProfile, ListCustomersInput, ListInvoicesInput, ListProductsInput, ProductPage, ProductProfile, SendInvoiceInput, SentInvoice, UpdateCustomerInput, UpdateInvoiceInput, UpdateProductInput
from .definitions import CONNECTOR_ID, APPROVED, APPROVE_INVOICE_DEFINITION, ARCHIVED, ARCHIVE_PRODUCT_DEFINITION, CREATED, CREATE_CUSTOMER_DEFINITION, CREATE_INVOICE_DEFINITION, CREATE_PRODUCT_DEFINITION, DEFECT, DELETED, DELETE_CUSTOMER_DEFINITION, DELETE_INVOICE_DEFINITION, FOUND, GET_CUSTOMER_DEFINITION, GET_INVOICE_DEFINITION, GET_PRODUCT_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CUSTOMERS_DEFINITION, LIST_INVOICES_DEFINITION, LIST_PRODUCTS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SEND_INVOICE_DEFINITION, SENT, UNCERTAIN, UPDATED, UPDATE_CUSTOMER_DEFINITION, UPDATE_INVOICE_DEFINITION, UPDATE_PRODUCT_DEFINITION

def get_customer_found(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_customer_found, '__module__', "dex_connectors.wave.wavemock")

def get_customer_not_found(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_customer_not_found, '__module__', "dex_connectors.wave.wavemock")

def get_customer_provider_rejected(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_customer_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def get_customer_invalid_response(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_customer_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def get_customer_defect(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_customer_defect, '__module__', "dex_connectors.wave.wavemock")

def get_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_customer_retry, '__module__', "dex_connectors.wave.wavemock")

def get_customer_found_default() -> Case[CustomerProfile]:
    return Case.branch_result(FOUND, CustomerProfile(business_id='business-1', id='customer-1', name='Example Customer'))

setattr(get_customer_found_default, '__module__', "dex_connectors.wave.wavemock")

def list_customers_listed(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_customers_listed, '__module__', "dex_connectors.wave.wavemock")

def list_customers_not_found(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_customers_not_found, '__module__', "dex_connectors.wave.wavemock")

def list_customers_provider_rejected(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_customers_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def list_customers_invalid_response(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_customers_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def list_customers_defect(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_customers_defect, '__module__', "dex_connectors.wave.wavemock")

def list_customers_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerPage]:
    return Case.retry(failure, after_seconds)

setattr(list_customers_retry, '__module__', "dex_connectors.wave.wavemock")

def list_customers_listed_default() -> Case[CustomerPage]:
    return Case.branch_result(LISTED, CustomerPage(business_id='business-1', customers=(CustomerProfile(business_id='business-1', id='customer-1', name='Example Customer'),), current_page=1, total_pages=1, total_count=1))

setattr(list_customers_listed_default, '__module__', "dex_connectors.wave.wavemock")

def create_customer_created(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_customer_created, '__module__', "dex_connectors.wave.wavemock")

def create_customer_provider_rejected(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_customer_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def create_customer_uncertain(value: CustomerProfile, failure: Failure) -> Case[CustomerProfile]:
    return Case.uncertain(value, failure)

setattr(create_customer_uncertain, '__module__', "dex_connectors.wave.wavemock")

def create_customer_defect(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_customer_defect, '__module__', "dex_connectors.wave.wavemock")

def create_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerProfile]:
    return Case.retry(failure, after_seconds)

setattr(create_customer_retry, '__module__', "dex_connectors.wave.wavemock")

def create_customer_created_default() -> Case[CustomerProfile]:
    return Case.branch_result(CREATED, CustomerProfile(business_id='business-1', id='customer-1', name='Example Customer'))

setattr(create_customer_created_default, '__module__', "dex_connectors.wave.wavemock")

def update_customer_updated(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_customer_updated, '__module__', "dex_connectors.wave.wavemock")

def update_customer_provider_rejected(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_customer_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def update_customer_invalid_response(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_customer_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def update_customer_defect(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_customer_defect, '__module__', "dex_connectors.wave.wavemock")

def update_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerProfile]:
    return Case.retry(failure, after_seconds)

setattr(update_customer_retry, '__module__', "dex_connectors.wave.wavemock")

def update_customer_updated_default() -> Case[CustomerProfile]:
    return Case.branch_result(UPDATED, CustomerProfile(business_id='business-1', id='customer-1', name='Updated Customer'))

setattr(update_customer_updated_default, '__module__', "dex_connectors.wave.wavemock")

def delete_customer_deleted(value: DeletedCustomer, failure: Failure | None = None) -> Case[DeletedCustomer]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_customer_deleted, '__module__', "dex_connectors.wave.wavemock")

def delete_customer_provider_rejected(value: DeletedCustomer, failure: Failure | None = None) -> Case[DeletedCustomer]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_customer_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def delete_customer_invalid_response(value: DeletedCustomer, failure: Failure | None = None) -> Case[DeletedCustomer]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_customer_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def delete_customer_defect(value: DeletedCustomer, failure: Failure | None = None) -> Case[DeletedCustomer]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_customer_defect, '__module__', "dex_connectors.wave.wavemock")

def delete_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedCustomer]:
    return Case.retry(failure, after_seconds)

setattr(delete_customer_retry, '__module__', "dex_connectors.wave.wavemock")

def delete_customer_deleted_default() -> Case[DeletedCustomer]:
    return Case.branch_result(DELETED, DeletedCustomer(id='customer-1'))

setattr(delete_customer_deleted_default, '__module__', "dex_connectors.wave.wavemock")

def list_products_listed(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_products_listed, '__module__', "dex_connectors.wave.wavemock")

def list_products_not_found(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_products_not_found, '__module__', "dex_connectors.wave.wavemock")

def list_products_provider_rejected(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_products_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def list_products_invalid_response(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_products_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def list_products_defect(value: ProductPage, failure: Failure | None = None) -> Case[ProductPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_products_defect, '__module__', "dex_connectors.wave.wavemock")

def list_products_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductPage]:
    return Case.retry(failure, after_seconds)

setattr(list_products_retry, '__module__', "dex_connectors.wave.wavemock")

def list_products_listed_default() -> Case[ProductPage]:
    return Case.branch_result(LISTED, ProductPage(business_id='business-1', products=(ProductProfile(business_id='business-1', id='product-1', name='Example Product', unit_price='2.50'),), current_page=1, total_pages=1, total_count=1))

setattr(list_products_listed_default, '__module__', "dex_connectors.wave.wavemock")

def get_product_found(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_product_found, '__module__', "dex_connectors.wave.wavemock")

def get_product_not_found(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_product_not_found, '__module__', "dex_connectors.wave.wavemock")

def get_product_provider_rejected(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_product_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def get_product_invalid_response(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_product_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def get_product_defect(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_product_defect, '__module__', "dex_connectors.wave.wavemock")

def get_product_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_product_retry, '__module__', "dex_connectors.wave.wavemock")

def get_product_found_default() -> Case[ProductProfile]:
    return Case.branch_result(FOUND, ProductProfile(business_id='business-1', id='product-1', name='Example Product', unit_price='2.50'))

setattr(get_product_found_default, '__module__', "dex_connectors.wave.wavemock")

def create_product_created(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_product_created, '__module__', "dex_connectors.wave.wavemock")

def create_product_provider_rejected(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_product_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def create_product_uncertain(value: ProductProfile, failure: Failure) -> Case[ProductProfile]:
    return Case.uncertain(value, failure)

setattr(create_product_uncertain, '__module__', "dex_connectors.wave.wavemock")

def create_product_defect(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_product_defect, '__module__', "dex_connectors.wave.wavemock")

def create_product_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductProfile]:
    return Case.retry(failure, after_seconds)

setattr(create_product_retry, '__module__', "dex_connectors.wave.wavemock")

def create_product_created_default() -> Case[ProductProfile]:
    return Case.branch_result(CREATED, ProductProfile(business_id='business-1', id='product-1', name='Example Product', unit_price='2.50'))

setattr(create_product_created_default, '__module__', "dex_connectors.wave.wavemock")

def update_product_updated(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_product_updated, '__module__', "dex_connectors.wave.wavemock")

def update_product_provider_rejected(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_product_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def update_product_invalid_response(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_product_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def update_product_defect(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_product_defect, '__module__', "dex_connectors.wave.wavemock")

def update_product_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductProfile]:
    return Case.retry(failure, after_seconds)

setattr(update_product_retry, '__module__', "dex_connectors.wave.wavemock")

def update_product_updated_default() -> Case[ProductProfile]:
    return Case.branch_result(UPDATED, ProductProfile(business_id='business-1', id='product-1', name='Updated Product', unit_price='3.00'))

setattr(update_product_updated_default, '__module__', "dex_connectors.wave.wavemock")

def archive_product_archived(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(ARCHIVED, value, failure)

setattr(archive_product_archived, '__module__', "dex_connectors.wave.wavemock")

def archive_product_provider_rejected(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(archive_product_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def archive_product_invalid_response(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(archive_product_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def archive_product_defect(value: ProductProfile, failure: Failure | None = None) -> Case[ProductProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(archive_product_defect, '__module__', "dex_connectors.wave.wavemock")

def archive_product_retry(failure: Failure, after_seconds: float = 0) -> Case[ProductProfile]:
    return Case.retry(failure, after_seconds)

setattr(archive_product_retry, '__module__', "dex_connectors.wave.wavemock")

def archive_product_archived_default() -> Case[ProductProfile]:
    return Case.branch_result(ARCHIVED, ProductProfile(business_id='business-1', id='product-1', name='Example Product', unit_price='2.50', is_archived=True))

setattr(archive_product_archived_default, '__module__', "dex_connectors.wave.wavemock")

def list_invoices_listed(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_invoices_listed, '__module__', "dex_connectors.wave.wavemock")

def list_invoices_not_found(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_invoices_not_found, '__module__', "dex_connectors.wave.wavemock")

def list_invoices_provider_rejected(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_invoices_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def list_invoices_invalid_response(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_invoices_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def list_invoices_defect(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_invoices_defect, '__module__', "dex_connectors.wave.wavemock")

def list_invoices_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoicePage]:
    return Case.retry(failure, after_seconds)

setattr(list_invoices_retry, '__module__', "dex_connectors.wave.wavemock")

def list_invoices_listed_default() -> Case[InvoicePage]:
    return Case.branch_result(LISTED, InvoicePage(business_id='business-1', invoices=(InvoiceProfile(business_id='business-1', id='invoice-1', customer_id='customer-1', status='DRAFT', title='Example Invoice', invoice_number='1001'),), current_page=1, total_pages=1, total_count=1))

setattr(list_invoices_listed_default, '__module__', "dex_connectors.wave.wavemock")

def get_invoice_found(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_invoice_found, '__module__', "dex_connectors.wave.wavemock")

def get_invoice_not_found(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_invoice_not_found, '__module__', "dex_connectors.wave.wavemock")

def get_invoice_provider_rejected(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_invoice_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def get_invoice_invalid_response(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_invoice_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def get_invoice_defect(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_invoice_defect, '__module__', "dex_connectors.wave.wavemock")

def get_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoiceProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_invoice_retry, '__module__', "dex_connectors.wave.wavemock")

def get_invoice_found_default() -> Case[InvoiceProfile]:
    return Case.branch_result(FOUND, InvoiceProfile(business_id='business-1', id='invoice-1', customer_id='customer-1', status='DRAFT', title='Example Invoice', invoice_number='1001'))

setattr(get_invoice_found_default, '__module__', "dex_connectors.wave.wavemock")

def create_invoice_created(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_invoice_created, '__module__', "dex_connectors.wave.wavemock")

def create_invoice_provider_rejected(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_invoice_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def create_invoice_uncertain(value: InvoiceProfile, failure: Failure) -> Case[InvoiceProfile]:
    return Case.uncertain(value, failure)

setattr(create_invoice_uncertain, '__module__', "dex_connectors.wave.wavemock")

def create_invoice_defect(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_invoice_defect, '__module__', "dex_connectors.wave.wavemock")

def create_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoiceProfile]:
    return Case.retry(failure, after_seconds)

setattr(create_invoice_retry, '__module__', "dex_connectors.wave.wavemock")

def create_invoice_created_default() -> Case[InvoiceProfile]:
    return Case.branch_result(CREATED, InvoiceProfile(business_id='business-1', id='invoice-1', customer_id='customer-1', status='DRAFT', title='Example Invoice', invoice_number='1001'))

setattr(create_invoice_created_default, '__module__', "dex_connectors.wave.wavemock")

def update_invoice_updated(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_invoice_updated, '__module__', "dex_connectors.wave.wavemock")

def update_invoice_provider_rejected(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_invoice_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def update_invoice_invalid_response(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_invoice_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def update_invoice_defect(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_invoice_defect, '__module__', "dex_connectors.wave.wavemock")

def update_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoiceProfile]:
    return Case.retry(failure, after_seconds)

setattr(update_invoice_retry, '__module__', "dex_connectors.wave.wavemock")

def update_invoice_updated_default() -> Case[InvoiceProfile]:
    return Case.branch_result(UPDATED, InvoiceProfile(business_id='business-1', id='invoice-1', customer_id='customer-1', status='DRAFT', title='Updated Invoice', invoice_number='1001'))

setattr(update_invoice_updated_default, '__module__', "dex_connectors.wave.wavemock")

def approve_invoice_approved(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(APPROVED, value, failure)

setattr(approve_invoice_approved, '__module__', "dex_connectors.wave.wavemock")

def approve_invoice_provider_rejected(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(approve_invoice_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def approve_invoice_invalid_response(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(approve_invoice_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def approve_invoice_defect(value: InvoiceProfile, failure: Failure | None = None) -> Case[InvoiceProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(approve_invoice_defect, '__module__', "dex_connectors.wave.wavemock")

def approve_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoiceProfile]:
    return Case.retry(failure, after_seconds)

setattr(approve_invoice_retry, '__module__', "dex_connectors.wave.wavemock")

def approve_invoice_approved_default() -> Case[InvoiceProfile]:
    return Case.branch_result(APPROVED, InvoiceProfile(business_id='business-1', id='invoice-1', customer_id='customer-1', status='SAVED', title='Example Invoice', invoice_number='1001'))

setattr(approve_invoice_approved_default, '__module__', "dex_connectors.wave.wavemock")

def delete_invoice_deleted(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_invoice_deleted, '__module__', "dex_connectors.wave.wavemock")

def delete_invoice_provider_rejected(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_invoice_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def delete_invoice_invalid_response(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_invoice_invalid_response, '__module__', "dex_connectors.wave.wavemock")

def delete_invoice_defect(value: DeletedInvoice, failure: Failure | None = None) -> Case[DeletedInvoice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_invoice_defect, '__module__', "dex_connectors.wave.wavemock")

def delete_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedInvoice]:
    return Case.retry(failure, after_seconds)

setattr(delete_invoice_retry, '__module__', "dex_connectors.wave.wavemock")

def delete_invoice_deleted_default() -> Case[DeletedInvoice]:
    return Case.branch_result(DELETED, DeletedInvoice(id='invoice-1'))

setattr(delete_invoice_deleted_default, '__module__', "dex_connectors.wave.wavemock")

def send_invoice_sent(value: SentInvoice, failure: Failure | None = None) -> Case[SentInvoice]:
    return Case.branch_result(SENT, value, failure)

setattr(send_invoice_sent, '__module__', "dex_connectors.wave.wavemock")

def send_invoice_provider_rejected(value: SentInvoice, failure: Failure | None = None) -> Case[SentInvoice]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(send_invoice_provider_rejected, '__module__', "dex_connectors.wave.wavemock")

def send_invoice_uncertain(value: SentInvoice, failure: Failure) -> Case[SentInvoice]:
    return Case.uncertain(value, failure)

setattr(send_invoice_uncertain, '__module__', "dex_connectors.wave.wavemock")

def send_invoice_defect(value: SentInvoice, failure: Failure | None = None) -> Case[SentInvoice]:
    return Case.branch_result(DEFECT, value, failure)

setattr(send_invoice_defect, '__module__', "dex_connectors.wave.wavemock")

def send_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[SentInvoice]:
    return Case.retry(failure, after_seconds)

setattr(send_invoice_retry, '__module__', "dex_connectors.wave.wavemock")

def send_invoice_sent_default() -> Case[SentInvoice]:
    return Case.branch_result(SENT, SentInvoice(id='invoice-1'))

setattr(send_invoice_sent_default, '__module__', "dex_connectors.wave.wavemock")


class Mock:

    def __init__(self, connection_name: str = "wave") -> None:
        self.get_customer_script: Query[GetCustomerInput, CustomerProfile] = Query(GET_CUSTOMER_DEFINITION)
        self.get_customer_script.default(get_customer_found_default())
        self.list_customers_script: Query[ListCustomersInput, CustomerPage] = Query(LIST_CUSTOMERS_DEFINITION)
        self.list_customers_script.default(list_customers_listed_default())
        self.create_customer_script: Mutation[CreateCustomerInput, CustomerProfile] = Mutation(CREATE_CUSTOMER_DEFINITION)
        self.create_customer_script.default(create_customer_created_default())
        self.update_customer_script: Mutation[UpdateCustomerInput, CustomerProfile] = Mutation(UPDATE_CUSTOMER_DEFINITION)
        self.update_customer_script.default(update_customer_updated_default())
        self.delete_customer_script: Mutation[DeleteCustomerInput, DeletedCustomer] = Mutation(DELETE_CUSTOMER_DEFINITION)
        self.delete_customer_script.default(delete_customer_deleted_default())
        self.list_products_script: Query[ListProductsInput, ProductPage] = Query(LIST_PRODUCTS_DEFINITION)
        self.list_products_script.default(list_products_listed_default())
        self.get_product_script: Query[GetProductInput, ProductProfile] = Query(GET_PRODUCT_DEFINITION)
        self.get_product_script.default(get_product_found_default())
        self.create_product_script: Mutation[CreateProductInput, ProductProfile] = Mutation(CREATE_PRODUCT_DEFINITION)
        self.create_product_script.default(create_product_created_default())
        self.update_product_script: Mutation[UpdateProductInput, ProductProfile] = Mutation(UPDATE_PRODUCT_DEFINITION)
        self.update_product_script.default(update_product_updated_default())
        self.archive_product_script: Mutation[ArchiveProductInput, ProductProfile] = Mutation(ARCHIVE_PRODUCT_DEFINITION)
        self.archive_product_script.default(archive_product_archived_default())
        self.list_invoices_script: Query[ListInvoicesInput, InvoicePage] = Query(LIST_INVOICES_DEFINITION)
        self.list_invoices_script.default(list_invoices_listed_default())
        self.get_invoice_script: Query[GetInvoiceInput, InvoiceProfile] = Query(GET_INVOICE_DEFINITION)
        self.get_invoice_script.default(get_invoice_found_default())
        self.create_invoice_script: Mutation[CreateInvoiceInput, InvoiceProfile] = Mutation(CREATE_INVOICE_DEFINITION)
        self.create_invoice_script.default(create_invoice_created_default())
        self.update_invoice_script: Mutation[UpdateInvoiceInput, InvoiceProfile] = Mutation(UPDATE_INVOICE_DEFINITION)
        self.update_invoice_script.default(update_invoice_updated_default())
        self.approve_invoice_script: Mutation[ApproveInvoiceInput, InvoiceProfile] = Mutation(APPROVE_INVOICE_DEFINITION)
        self.approve_invoice_script.default(approve_invoice_approved_default())
        self.delete_invoice_script: Mutation[DeleteInvoiceInput, DeletedInvoice] = Mutation(DELETE_INVOICE_DEFINITION)
        self.delete_invoice_script.default(delete_invoice_deleted_default())
        self.send_invoice_script: Mutation[SendInvoiceInput, SentInvoice] = Mutation(SEND_INVOICE_DEFINITION)
        self.send_invoice_script.default(send_invoice_sent_default())
        self._connection = new_connection_with_operations(
            get_customer=self.get_customer_script,
            list_customers=self.list_customers_script,
            create_customer=self.create_customer_script,
            update_customer=self.update_customer_script,
            delete_customer=self.delete_customer_script,
            list_products=self.list_products_script,
            get_product=self.get_product_script,
            create_product=self.create_product_script,
            update_product=self.update_product_script,
            archive_product=self.archive_product_script,
            list_invoices=self.list_invoices_script,
            get_invoice=self.get_invoice_script,
            create_invoice=self.create_invoice_script,
            update_invoice=self.update_invoice_script,
            approve_invoice=self.approve_invoice_script,
            delete_invoice=self.delete_invoice_script,
            send_invoice=self.send_invoice_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.wave.wavemock")

__all__ = [
    "Mock",
    "get_customer_found",
    "get_customer_not_found",
    "get_customer_provider_rejected",
    "get_customer_invalid_response",
    "get_customer_defect",
    "get_customer_retry",
    "get_customer_found_default",
    "list_customers_listed",
    "list_customers_not_found",
    "list_customers_provider_rejected",
    "list_customers_invalid_response",
    "list_customers_defect",
    "list_customers_retry",
    "list_customers_listed_default",
    "create_customer_created",
    "create_customer_provider_rejected",
    "create_customer_uncertain",
    "create_customer_defect",
    "create_customer_retry",
    "create_customer_created_default",
    "update_customer_updated",
    "update_customer_provider_rejected",
    "update_customer_invalid_response",
    "update_customer_defect",
    "update_customer_retry",
    "update_customer_updated_default",
    "delete_customer_deleted",
    "delete_customer_provider_rejected",
    "delete_customer_invalid_response",
    "delete_customer_defect",
    "delete_customer_retry",
    "delete_customer_deleted_default",
    "list_products_listed",
    "list_products_not_found",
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
    "create_product_provider_rejected",
    "create_product_uncertain",
    "create_product_defect",
    "create_product_retry",
    "create_product_created_default",
    "update_product_updated",
    "update_product_provider_rejected",
    "update_product_invalid_response",
    "update_product_defect",
    "update_product_retry",
    "update_product_updated_default",
    "archive_product_archived",
    "archive_product_provider_rejected",
    "archive_product_invalid_response",
    "archive_product_defect",
    "archive_product_retry",
    "archive_product_archived_default",
    "list_invoices_listed",
    "list_invoices_not_found",
    "list_invoices_provider_rejected",
    "list_invoices_invalid_response",
    "list_invoices_defect",
    "list_invoices_retry",
    "list_invoices_listed_default",
    "get_invoice_found",
    "get_invoice_not_found",
    "get_invoice_provider_rejected",
    "get_invoice_invalid_response",
    "get_invoice_defect",
    "get_invoice_retry",
    "get_invoice_found_default",
    "create_invoice_created",
    "create_invoice_provider_rejected",
    "create_invoice_uncertain",
    "create_invoice_defect",
    "create_invoice_retry",
    "create_invoice_created_default",
    "update_invoice_updated",
    "update_invoice_provider_rejected",
    "update_invoice_invalid_response",
    "update_invoice_defect",
    "update_invoice_retry",
    "update_invoice_updated_default",
    "approve_invoice_approved",
    "approve_invoice_provider_rejected",
    "approve_invoice_invalid_response",
    "approve_invoice_defect",
    "approve_invoice_retry",
    "approve_invoice_approved_default",
    "delete_invoice_deleted",
    "delete_invoice_provider_rejected",
    "delete_invoice_invalid_response",
    "delete_invoice_defect",
    "delete_invoice_retry",
    "delete_invoice_deleted_default",
    "send_invoice_sent",
    "send_invoice_provider_rejected",
    "send_invoice_uncertain",
    "send_invoice_defect",
    "send_invoice_retry",
    "send_invoice_sent_default",
]
