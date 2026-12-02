# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetCustomerInput selects a customer inside one Wave business.
@dataclass(frozen=True, slots=True)
class GetCustomerInput:
    # BusinessID is the exact GraphQL ID of the Wave business.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # CustomerID is the exact GraphQL ID of the customer.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})


setattr(GetCustomerInput, '__module__', 'dex_connectors.wave.models')


# CustomerProfile contains the selected customer ID and name.
@dataclass(frozen=True, slots=True)
class CustomerProfile:
    # BusinessID is the business used for the query.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # ID is the customer GraphQL ID returned by Wave.
    id: str = ''
    # Name is the customer's display name.
    name: str = ''


setattr(CustomerProfile, '__module__', 'dex_connectors.wave.models')


# ListCustomersInput selects a business and one 1-based page.
@dataclass(frozen=True, slots=True)
class ListCustomersInput:
    # BusinessID is the exact Wave business ID.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # Page is the 1-based page number.
    page: int = 0
    # PageSize is the number of customers, from 1 to 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize'})


setattr(ListCustomersInput, '__module__', 'dex_connectors.wave.models')


# CustomerPage is one page of customers within a business.
@dataclass(frozen=True, slots=True)
class CustomerPage:
    # BusinessID identifies the queried business.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # Customers contains returned customer identities and names.
    customers: tuple[CustomerProfile, ...] = ()
    # CurrentPage is the returned 1-based page.
    current_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'currentPage'})
    # TotalPages is the number of available pages.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})
    # TotalCount is the number of matching customers.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'customers', _replace_nil_slices(self.customers, 1))


CustomerPage.__annotations__['customers'] = tuple[CustomerProfile, ...] | None
CustomerPage.__dataclass_fields__['customers'].type = tuple[CustomerProfile, ...] | None
setattr(CustomerPage, '__module__', 'dex_connectors.wave.models')


# CreateCustomerInput names a customer within one business.
@dataclass(frozen=True, slots=True)
class CreateCustomerInput:
    # BusinessID is the exact Wave business ID.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # Name is the customer's display name.
    name: str = ''


setattr(CreateCustomerInput, '__module__', 'dex_connectors.wave.models')


# UpdateCustomerInput replaces a customer's display name.
@dataclass(frozen=True, slots=True)
class UpdateCustomerInput:
    # BusinessID identifies the business for the returned profile.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # CustomerID is the exact Wave customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # Name is the replacement display name.
    name: str = ''


setattr(UpdateCustomerInput, '__module__', 'dex_connectors.wave.models')


# DeleteCustomerInput identifies a customer to delete.
@dataclass(frozen=True, slots=True)
class DeleteCustomerInput:
    # CustomerID is the exact Wave customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})


setattr(DeleteCustomerInput, '__module__', 'dex_connectors.wave.models')


# DeletedCustomer identifies a deleted customer.
@dataclass(frozen=True, slots=True)
class DeletedCustomer:
    # ID is the deleted Wave customer ID.
    id: str = ''


setattr(DeletedCustomer, '__module__', 'dex_connectors.wave.models')


# ListProductsInput selects one page of products in a business.
@dataclass(frozen=True, slots=True)
class ListProductsInput:
    # BusinessID is the exact Wave business ID.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # Page is the 1-based page number.
    page: int = 0
    # PageSize is the number of products, from 1 to 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize'})


setattr(ListProductsInput, '__module__', 'dex_connectors.wave.models')


# ProductProfile contains public Wave product or service metadata.
@dataclass(frozen=True, slots=True)
class ProductProfile:
    # BusinessID identifies the owning business.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # ID is the Wave product ID.
    id: str = ''
    # Name is the product display name.
    name: str = ''
    # Description is optional product text.
    description: str = ''
    # UnitPrice is the decimal price in the business's major currency unit.
    unit_price: str = _dataclass_field(default='', metadata={'dex_json_name': 'unitPrice'})
    # IsArchived reports whether the product is archived.
    is_archived: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'isArchived'})


setattr(ProductProfile, '__module__', 'dex_connectors.wave.models')


# ProductPage is one page of Wave products.
@dataclass(frozen=True, slots=True)
class ProductPage:
    # BusinessID identifies the queried business.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # Products contains the returned products.
    products: tuple[ProductProfile, ...] = ()
    # CurrentPage is the returned 1-based page.
    current_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'currentPage'})
    # TotalPages is the number of available pages.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})
    # TotalCount is the number of matching products.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'products', _replace_nil_slices(self.products, 1))


ProductPage.__annotations__['products'] = tuple[ProductProfile, ...] | None
ProductPage.__dataclass_fields__['products'].type = tuple[ProductProfile, ...] | None
setattr(ProductPage, '__module__', 'dex_connectors.wave.models')


# GetProductInput selects one product within a business.
@dataclass(frozen=True, slots=True)
class GetProductInput:
    # BusinessID is the exact Wave business ID.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # ProductID is the exact Wave product ID.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})


setattr(GetProductInput, '__module__', 'dex_connectors.wave.models')


# CreateProductInput defines a sold product and its income account.
@dataclass(frozen=True, slots=True)
class CreateProductInput:
    # BusinessID is the owning Wave business ID.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # Name is the new product name.
    name: str = ''
    # Description is optional product text.
    description: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # UnitPrice is a nonnegative decimal amount in the business's major currency unit, with at most five fractional digits.
    unit_price: str = _dataclass_field(default='', metadata={'dex_json_name': 'unitPrice'})
    # IncomeAccountID is a Wave income account ID for a sold product.
    income_account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'incomeAccountId'})


setattr(CreateProductInput, '__module__', 'dex_connectors.wave.models')


# UpdateProductInput replaces a product's name and unit price.
@dataclass(frozen=True, slots=True)
class UpdateProductInput:
    # BusinessID identifies the business for the returned profile.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # ProductID is the exact Wave product ID.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})
    # Name is the replacement product name.
    name: str = ''
    # UnitPrice is the replacement decimal price in the business's major currency unit.
    unit_price: str = _dataclass_field(default='', metadata={'dex_json_name': 'unitPrice'})


setattr(UpdateProductInput, '__module__', 'dex_connectors.wave.models')


# ArchiveProductInput identifies a product to archive.
@dataclass(frozen=True, slots=True)
class ArchiveProductInput:
    # BusinessID identifies the business for the returned profile.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # ProductID is the exact Wave product ID.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})


setattr(ArchiveProductInput, '__module__', 'dex_connectors.wave.models')


# ListInvoicesInput selects a business and one invoice page.
@dataclass(frozen=True, slots=True)
class ListInvoicesInput:
    # BusinessID is the exact Wave business ID.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # Page is the 1-based page number.
    page: int = 0
    # PageSize is the number of invoices, from 1 to 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize'})


setattr(ListInvoicesInput, '__module__', 'dex_connectors.wave.models')


# InvoiceProfile contains public Wave invoice metadata.
@dataclass(frozen=True, slots=True)
class InvoiceProfile:
    # BusinessID identifies the queried business.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # ID is the Wave invoice ID.
    id: str = ''
    # CustomerID identifies the invoice customer.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # Status is the Wave invoice status.
    status: str = ''
    # Title is the invoice title.
    title: str = ''
    # InvoiceNumber is the Wave invoice number.
    invoice_number: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceNumber'})


setattr(InvoiceProfile, '__module__', 'dex_connectors.wave.models')


# InvoicePage contains one page of invoices.
@dataclass(frozen=True, slots=True)
class InvoicePage:
    # BusinessID identifies the queried business.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # Invoices contains the returned invoices.
    invoices: tuple[InvoiceProfile, ...] = ()
    # CurrentPage is the returned 1-based page.
    current_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'currentPage'})
    # TotalPages is the number of available pages.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})
    # TotalCount is the number of matching invoices.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'invoices', _replace_nil_slices(self.invoices, 1))


InvoicePage.__annotations__['invoices'] = tuple[InvoiceProfile, ...] | None
InvoicePage.__dataclass_fields__['invoices'].type = tuple[InvoiceProfile, ...] | None
setattr(InvoicePage, '__module__', 'dex_connectors.wave.models')


# GetInvoiceInput selects one invoice within a business.
@dataclass(frozen=True, slots=True)
class GetInvoiceInput:
    # BusinessID is the exact Wave business ID.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # InvoiceID is the exact Wave invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})


setattr(GetInvoiceInput, '__module__', 'dex_connectors.wave.models')


# CreateInvoiceInput creates one invoice line for a customer and product.
@dataclass(frozen=True, slots=True)
class CreateInvoiceInput:
    # BusinessID is the owning Wave business ID.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # CustomerID is the Wave customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # ProductID is the Wave product ID for the first line item.
    product_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'productId'})


setattr(CreateInvoiceInput, '__module__', 'dex_connectors.wave.models')


# UpdateInvoiceInput replaces an invoice title.
@dataclass(frozen=True, slots=True)
class UpdateInvoiceInput:
    # BusinessID identifies the business for the returned profile.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # InvoiceID is the exact Wave invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})
    # Title is the replacement invoice title.
    title: str = ''


setattr(UpdateInvoiceInput, '__module__', 'dex_connectors.wave.models')


# ApproveInvoiceInput identifies an invoice to approve.
@dataclass(frozen=True, slots=True)
class ApproveInvoiceInput:
    # BusinessID identifies the business for the returned profile.
    business_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'businessId'})
    # InvoiceID is the exact Wave invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})


setattr(ApproveInvoiceInput, '__module__', 'dex_connectors.wave.models')


# DeleteInvoiceInput identifies an invoice to delete.
@dataclass(frozen=True, slots=True)
class DeleteInvoiceInput:
    # InvoiceID is the exact Wave invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})


setattr(DeleteInvoiceInput, '__module__', 'dex_connectors.wave.models')


# DeletedInvoice identifies an invoice removed by Wave.
@dataclass(frozen=True, slots=True)
class DeletedInvoice:
    # ID is the deleted Wave invoice ID.
    id: str = ''


setattr(DeletedInvoice, '__module__', 'dex_connectors.wave.models')


# SendInvoiceInput addresses an approved invoice email.
@dataclass(frozen=True, slots=True)
class SendInvoiceInput:
    # InvoiceID is the exact approved Wave invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})
    # To contains recipient email addresses.
    to: tuple[str, ...] = ()
    # AttachPDF includes an invoice PDF in the email when true.
    attach_pdf: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'attachPDF'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'to', _replace_nil_slices(self.to, 1))


SendInvoiceInput.__annotations__['to'] = tuple[str, ...] | None
SendInvoiceInput.__dataclass_fields__['to'].type = tuple[str, ...] | None
setattr(SendInvoiceInput, '__module__', 'dex_connectors.wave.models')


# SentInvoice identifies an invoice queued for email delivery.
@dataclass(frozen=True, slots=True)
class SentInvoice:
    # ID is the Wave invoice ID queued for sending.
    id: str = ''


setattr(SentInvoice, '__module__', 'dex_connectors.wave.models')
