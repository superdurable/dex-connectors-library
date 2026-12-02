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


# ListPaymentsInput selects a Square payment page.
@dataclass(frozen=True, slots=True)
class ListPaymentsInput:
    # Cursor continues a previous page; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListPaymentsInput, '__module__', 'dex_connectors.square.models')


# Money is a Square integer amount in the currency's smallest denomination.
@dataclass(frozen=True, slots=True)
class Money:
    # Amount is an integer count of the currency's smallest unit.
    amount: int = 0
    # Currency is the ISO currency code.
    currency: str = ''


setattr(Money, '__module__', 'dex_connectors.square.models')


# Payment is a minimal Square payment summary.
@dataclass(frozen=True, slots=True)
class Payment:
    # ID is the Square payment ID.
    id: str = ''
    # Status is the provider payment status.
    status: str = ''
    # AmountMoney is the charged amount.
    amount_money: Money = _dataclass_field(default_factory=Money)


setattr(Payment, '__module__', 'dex_connectors.square.models')


# PaymentPage is one Square payment page.
@dataclass(frozen=True, slots=True)
class PaymentPage:
    # Payments contains payments, possibly none.
    payments: tuple[Payment, ...] = ()
    # Cursor continues listing when set.
    cursor: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'payments', _replace_nil_slices(self.payments, 1))


PaymentPage.__annotations__['payments'] = tuple[Payment, ...] | None
PaymentPage.__dataclass_fields__['payments'].type = tuple[Payment, ...] | None
setattr(PaymentPage, '__module__', 'dex_connectors.square.models')


# GetPaymentInput identifies one Square payment.
@dataclass(frozen=True, slots=True)
class GetPaymentInput:
    # PaymentID is the Square payment ID.
    payment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentId'})


setattr(GetPaymentInput, '__module__', 'dex_connectors.square.models')


# CreatePaymentInput records a cash or external payment without persisting payment tokens in a Dex Flow.
@dataclass(frozen=True, slots=True)
class CreatePaymentInput:
    # SourceID is CASH or EXTERNAL; payment tokens must not be persisted in Flow input.
    source_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'sourceId'})
    # AmountMoney is the positive payment amount in minor currency units.
    amount_money: Money = _dataclass_field(default_factory=Money, metadata={'dex_json_name': 'amountMoney'})


setattr(CreatePaymentInput, '__module__', 'dex_connectors.square.models')


# UpdatePaymentInput changes the amount of an approved payment.
@dataclass(frozen=True, slots=True)
class UpdatePaymentInput:
    # PaymentID identifies an approved Square payment.
    payment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentId'})
    # AmountMoney is the replacement amount in minor currency units.
    amount_money: Money = _dataclass_field(default_factory=Money, metadata={'dex_json_name': 'amountMoney'})


setattr(UpdatePaymentInput, '__module__', 'dex_connectors.square.models')


# CancelPaymentInput identifies an approved payment to void.
@dataclass(frozen=True, slots=True)
class CancelPaymentInput:
    # PaymentID identifies the approved Square payment.
    payment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentId'})


setattr(CancelPaymentInput, '__module__', 'dex_connectors.square.models')


# CompletePaymentInput identifies an approved payment to capture.
@dataclass(frozen=True, slots=True)
class CompletePaymentInput:
    # PaymentID identifies the approved Square payment.
    payment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentId'})


setattr(CompletePaymentInput, '__module__', 'dex_connectors.square.models')


# ListRefundsInput selects one refund page.
@dataclass(frozen=True, slots=True)
class ListRefundsInput:
    # Cursor continues a previous page; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListRefundsInput, '__module__', 'dex_connectors.square.models')


# Refund is a Square payment refund summary.
@dataclass(frozen=True, slots=True)
class Refund:
    # ID is the Square refund ID.
    id: str = ''
    # PaymentID is the payment associated with this refund.
    payment_id: str = ''
    # Status is the provider refund status, such as PENDING or COMPLETED.
    status: str = ''
    # AmountMoney is the amount refunded in minor currency units.
    amount_money: Money = _dataclass_field(default_factory=Money)


setattr(Refund, '__module__', 'dex_connectors.square.models')


# RefundPage is one page of Square refunds.
@dataclass(frozen=True, slots=True)
class RefundPage:
    # Refunds contains zero or more refunds.
    refunds: tuple[Refund, ...] = ()
    # Cursor continues listing when set.
    cursor: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'refunds', _replace_nil_slices(self.refunds, 1))


RefundPage.__annotations__['refunds'] = tuple[Refund, ...] | None
RefundPage.__dataclass_fields__['refunds'].type = tuple[Refund, ...] | None
setattr(RefundPage, '__module__', 'dex_connectors.square.models')


# GetRefundInput identifies one Square refund.
@dataclass(frozen=True, slots=True)
class GetRefundInput:
    # RefundID is the Square refund ID.
    refund_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'refundId'})


setattr(GetRefundInput, '__module__', 'dex_connectors.square.models')


# RefundPaymentInput requests a positive refund amount for a completed payment.
@dataclass(frozen=True, slots=True)
class RefundPaymentInput:
    # PaymentID is the completed Square payment to refund.
    payment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentId'})
    # AmountMoney is the positive amount to refund in minor currency units.
    amount_money: Money = _dataclass_field(default_factory=Money, metadata={'dex_json_name': 'amountMoney'})


setattr(RefundPaymentInput, '__module__', 'dex_connectors.square.models')


# ListCustomersInput selects one Square customer page.
@dataclass(frozen=True, slots=True)
class ListCustomersInput:
    # Cursor continues a previous page; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListCustomersInput, '__module__', 'dex_connectors.square.models')


# Customer is the connector-safe subset of a Square customer profile.
@dataclass(frozen=True, slots=True)
class Customer:
    # ID is the Square customer ID.
    id: str = ''
    # GivenName is the customer's first name when present.
    given_name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # FamilyName is the customer's last name when present.
    family_name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # EmailAddress is the customer's email address when present.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ReferenceID is the seller's optional external system reference.
    reference_id: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(Customer, '__module__', 'dex_connectors.square.models')


# CustomerPage is one page of Square customer profiles.
@dataclass(frozen=True, slots=True)
class CustomerPage:
    # Customers contains zero or more profiles.
    customers: tuple[Customer, ...] = ()
    # Cursor continues listing when set.
    cursor: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'customers', _replace_nil_slices(self.customers, 1))


CustomerPage.__annotations__['customers'] = tuple[Customer, ...] | None
CustomerPage.__dataclass_fields__['customers'].type = tuple[Customer, ...] | None
setattr(CustomerPage, '__module__', 'dex_connectors.square.models')


# SearchCustomersInput finds profiles by exact email or external reference.
@dataclass(frozen=True, slots=True)
class SearchCustomersInput:
    # EmailAddress matches a customer's email address exactly when set.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})
    # ReferenceID matches a customer's external reference exactly when set.
    reference_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'referenceId', 'dex_json_omit_default': True})
    # Cursor continues a previous search page; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SearchCustomersInput, '__module__', 'dex_connectors.square.models')


# GetCustomerInput identifies one Square customer.
@dataclass(frozen=True, slots=True)
class GetCustomerInput:
    # CustomerID is the Square customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})


setattr(GetCustomerInput, '__module__', 'dex_connectors.square.models')


# CreateCustomerInput supplies public profile fields for a new Square customer.
@dataclass(frozen=True, slots=True)
class CreateCustomerInput:
    # GivenName is the customer's first name; at least one name or email is required.
    given_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'givenName', 'dex_json_omit_default': True})
    # FamilyName is the customer's last name; at least one name or email is required.
    family_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'familyName', 'dex_json_omit_default': True})
    # EmailAddress is the customer's email address; at least one name or email is required.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})
    # ReferenceID is an optional external system reference, not an idempotency key.
    reference_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'referenceId', 'dex_json_omit_default': True})


setattr(CreateCustomerInput, '__module__', 'dex_connectors.square.models')


# UpdateCustomerInput replaces selected public fields on an existing Square customer.
@dataclass(frozen=True, slots=True)
class UpdateCustomerInput:
    # CustomerID is the Square customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # GivenName replaces the first name when nonblank.
    given_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'givenName', 'dex_json_omit_default': True})
    # FamilyName replaces the last name when nonblank.
    family_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'familyName', 'dex_json_omit_default': True})
    # EmailAddress replaces the email address when nonblank.
    email_address: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailAddress', 'dex_json_omit_default': True})


setattr(UpdateCustomerInput, '__module__', 'dex_connectors.square.models')


# DeleteCustomerInput identifies a Square customer to delete.
@dataclass(frozen=True, slots=True)
class DeleteCustomerInput:
    # CustomerID is the Square customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})


setattr(DeleteCustomerInput, '__module__', 'dex_connectors.square.models')


# DeletedCustomer reports the deleted Square customer ID.
@dataclass(frozen=True, slots=True)
class DeletedCustomer:
    # CustomerID is the deleted Square customer ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})


setattr(DeletedCustomer, '__module__', 'dex_connectors.square.models')


# SearchOrdersInput searches orders for one seller location.
@dataclass(frozen=True, slots=True)
class SearchOrdersInput:
    # LocationID is a Square seller location ID from the Locations API or Dashboard.
    location_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'locationId'})
    # Cursor continues a previous page; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SearchOrdersInput, '__module__', 'dex_connectors.square.models')


# Order is the connector-safe subset of a Square order.
@dataclass(frozen=True, slots=True)
class Order:
    # ID is the Square order ID.
    id: str = ''
    # LocationID identifies the seller location.
    location_id: str = ''
    # State is the order state, such as OPEN or COMPLETED.
    state: str = ''
    # Version is Square's optimistic concurrency version.
    version: int = 0
    # ReferenceID is the seller's optional external reference.
    reference_id: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(Order, '__module__', 'dex_connectors.square.models')


# OrderPage is one page of Square orders.
@dataclass(frozen=True, slots=True)
class OrderPage:
    # Orders contains zero or more matching orders.
    orders: tuple[Order, ...] = ()
    # Cursor continues the search when set.
    cursor: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'orders', _replace_nil_slices(self.orders, 1))


OrderPage.__annotations__['orders'] = tuple[Order, ...] | None
OrderPage.__dataclass_fields__['orders'].type = tuple[Order, ...] | None
setattr(OrderPage, '__module__', 'dex_connectors.square.models')


# GetOrderInput identifies one Square order.
@dataclass(frozen=True, slots=True)
class GetOrderInput:
    # OrderID is the Square order ID.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})


setattr(GetOrderInput, '__module__', 'dex_connectors.square.models')


# CreateOrderInput creates a single custom line item order.
@dataclass(frozen=True, slots=True)
class CreateOrderInput:
    # LocationID is the seller location that owns the order.
    location_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'locationId'})
    # LineItemName is the custom product or service name.
    line_item_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lineItemName'})
    # Quantity is a positive decimal count formatted as a string, such as "1".
    quantity: str = ''
    # BasePriceMoney is the unit price in minor currency units.
    base_price_money: Money = _dataclass_field(default_factory=Money, metadata={'dex_json_name': 'basePriceMoney'})
    # ReferenceID is an optional external system reference.
    reference_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'referenceId', 'dex_json_omit_default': True})


setattr(CreateOrderInput, '__module__', 'dex_connectors.square.models')


# UpdateOrderInput changes the external reference of an open Square order.
@dataclass(frozen=True, slots=True)
class UpdateOrderInput:
    # OrderID is the Square order ID.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})
    # Version is the current order version from GetOrder or SearchOrders.
    version: int = 0
    # ReferenceID is the new external system reference.
    reference_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'referenceId'})


setattr(UpdateOrderInput, '__module__', 'dex_connectors.square.models')


# ListCatalogObjectsInput selects one catalog item page.
@dataclass(frozen=True, slots=True)
class ListCatalogObjectsInput:
    # Cursor continues a previous page; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListCatalogObjectsInput, '__module__', 'dex_connectors.square.models')


# CatalogPage is one page of Square catalog items.
@dataclass(frozen=True, slots=True)
class CatalogPage:
    # Objects contains complete provider catalog objects for the page.
    objects: tuple[dict[str, Any] | None, ...] = ()
    # Cursor continues listing or searching when set.
    cursor: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'objects', _replace_nil_slices(self.objects, 1))


CatalogPage.__annotations__['objects'] = tuple[dict[str, Any] | None, ...] | None
CatalogPage.__dataclass_fields__['objects'].type = tuple[dict[str, Any] | None, ...] | None
setattr(CatalogPage, '__module__', 'dex_connectors.square.models')


# SearchCatalogObjectsInput searches item names and descriptions by one keyword.
@dataclass(frozen=True, slots=True)
class SearchCatalogObjectsInput:
    # Keyword is one nonblank text search term.
    keyword: str = ''
    # Cursor continues a previous search page; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SearchCatalogObjectsInput, '__module__', 'dex_connectors.square.models')


# GetCatalogObjectInput identifies one Square catalog object.
@dataclass(frozen=True, slots=True)
class GetCatalogObjectInput:
    # ObjectID is the Square catalog object ID.
    object_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'objectId'})


setattr(GetCatalogObjectInput, '__module__', 'dex_connectors.square.models')


# CatalogObject contains the complete Square catalog object for round-trip replacement.
@dataclass(frozen=True, slots=True)
class CatalogObject:
    # Object preserves Square object fields, including child variations, for a full-replacement upsert.
    object: dict[str, Any] | None = None


setattr(CatalogObject, '__module__', 'dex_connectors.square.models')


# UpsertCatalogObjectInput supplies a complete Square ITEM object for creation or replacement.
@dataclass(frozen=True, slots=True)
class UpsertCatalogObjectInput:
    # Object is the complete provider CatalogObject, including all fields and child variations to keep.
    object: dict[str, Any] | None = None


setattr(UpsertCatalogObjectInput, '__module__', 'dex_connectors.square.models')


# DeleteCatalogObjectInput identifies one Square catalog object to delete.
@dataclass(frozen=True, slots=True)
class DeleteCatalogObjectInput:
    # ObjectID is the Square catalog object ID.
    object_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'objectId'})


setattr(DeleteCatalogObjectInput, '__module__', 'dex_connectors.square.models')


# DeletedCatalogObjects reports every object ID removed by a cascading delete.
@dataclass(frozen=True, slots=True)
class DeletedCatalogObjects:
    # DeletedObjectIDs includes the requested object and any dependent variations.
    deleted_object_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'deletedObjectIds'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'deleted_object_ids', _replace_nil_slices(self.deleted_object_ids, 1))


DeletedCatalogObjects.__annotations__['deleted_object_ids'] = tuple[str, ...] | None
DeletedCatalogObjects.__dataclass_fields__['deleted_object_ids'].type = tuple[str, ...] | None
setattr(DeletedCatalogObjects, '__module__', 'dex_connectors.square.models')


# RetrieveInventoryCountInput identifies one catalog variation and optional location.
@dataclass(frozen=True, slots=True)
class RetrieveInventoryCountInput:
    # CatalogObjectID is the Square ITEM_VARIATION ID.
    catalog_object_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'catalogObjectId'})
    # LocationID restricts the read to one location; blank includes all locations.
    location_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'locationId', 'dex_json_omit_default': True})
    # Cursor continues a previous inventory page; blank starts at the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(RetrieveInventoryCountInput, '__module__', 'dex_connectors.square.models')


# InventoryCount is Square's computed quantity for a catalog variation at a location.
@dataclass(frozen=True, slots=True)
class InventoryCount:
    # CatalogObjectID identifies the catalog variation.
    catalog_object_id: str = ''
    # LocationID identifies the seller location.
    location_id: str = ''
    # State is the inventory state, such as IN_STOCK.
    state: str = ''
    # Quantity is Square's decimal quantity string.
    quantity: str = ''


setattr(InventoryCount, '__module__', 'dex_connectors.square.models')


# InventoryCounts is one page of Square inventory counts.
@dataclass(frozen=True, slots=True)
class InventoryCounts:
    # Counts contains the computed inventory quantities.
    counts: tuple[InventoryCount, ...] = ()
    # Cursor continues a paginated inventory read when set.
    cursor: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'counts', _replace_nil_slices(self.counts, 1))


InventoryCounts.__annotations__['counts'] = tuple[InventoryCount, ...] | None
InventoryCounts.__dataclass_fields__['counts'].type = tuple[InventoryCount, ...] | None
setattr(InventoryCounts, '__module__', 'dex_connectors.square.models')


# ListInvoicesInput selects one invoice page for a seller location.
@dataclass(frozen=True, slots=True)
class ListInvoicesInput:
    # LocationID is the Square location ID.
    location_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'locationId'})
    # Cursor continues a previous page; blank starts with the first page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListInvoicesInput, '__module__', 'dex_connectors.square.models')


# InvoicePage is one page of Square invoices.
@dataclass(frozen=True, slots=True)
class InvoicePage:
    # Invoices contains the returned provider invoice objects.
    invoices: tuple[dict[str, Any] | None, ...] = ()
    # Cursor continues the list when set.
    cursor: str = ''

    def __post_init__(self) -> None:
        object.__setattr__(self, 'invoices', _replace_nil_slices(self.invoices, 1))


InvoicePage.__annotations__['invoices'] = tuple[dict[str, Any] | None, ...] | None
InvoicePage.__dataclass_fields__['invoices'].type = tuple[dict[str, Any] | None, ...] | None
setattr(InvoicePage, '__module__', 'dex_connectors.square.models')


# GetInvoiceInput identifies one Square invoice.
@dataclass(frozen=True, slots=True)
class GetInvoiceInput:
    # InvoiceID is the Square invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})


setattr(GetInvoiceInput, '__module__', 'dex_connectors.square.models')


# Invoice preserves a Square invoice, including the payment schedule and recipient.
@dataclass(frozen=True, slots=True)
class Invoice:
    # Invoice is the complete provider invoice object returned by Square.
    invoice: dict[str, Any] | None = None


setattr(Invoice, '__module__', 'dex_connectors.square.models')


# CreateInvoiceInput creates a single-balance draft invoice delivered by email.
@dataclass(frozen=True, slots=True)
class CreateInvoiceInput:
    # OrderID is an open Square order not already associated with an invoice.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})
    # LocationID is the order's Square location ID.
    location_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'locationId'})
    # CustomerID is a Square customer with an email address.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # DueDate is the balance due date in YYYY-MM-DD format.
    due_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'dueDate'})


setattr(CreateInvoiceInput, '__module__', 'dex_connectors.square.models')


# UpdateInvoiceInput changes an invoice description with optimistic version control.
@dataclass(frozen=True, slots=True)
class UpdateInvoiceInput:
    # InvoiceID is the Square invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})
    # Version is the current Square invoice version, including zero for a new draft.
    version: int = 0
    # Description replaces the invoice description; blank clears it.
    description: str = ''


setattr(UpdateInvoiceInput, '__module__', 'dex_connectors.square.models')


# PublishInvoiceInput publishes a draft invoice at its current version.
@dataclass(frozen=True, slots=True)
class PublishInvoiceInput:
    # InvoiceID is the Square invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})
    # Version is the current Square invoice version.
    version: int = 0


setattr(PublishInvoiceInput, '__module__', 'dex_connectors.square.models')


# CancelInvoiceInput cancels a published invoice at its current version.
@dataclass(frozen=True, slots=True)
class CancelInvoiceInput:
    # InvoiceID is the Square invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})
    # Version is the current Square invoice version.
    version: int = 0


setattr(CancelInvoiceInput, '__module__', 'dex_connectors.square.models')


# DeleteInvoiceInput deletes a draft invoice at its current version.
@dataclass(frozen=True, slots=True)
class DeleteInvoiceInput:
    # InvoiceID is the Square invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})
    # Version is the current Square invoice version.
    version: int = 0


setattr(DeleteInvoiceInput, '__module__', 'dex_connectors.square.models')


# DeletedInvoice confirms deletion of a draft invoice.
@dataclass(frozen=True, slots=True)
class DeletedInvoice:
    # InvoiceID is the deleted Square invoice ID.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})


setattr(DeletedInvoice, '__module__', 'dex_connectors.square.models')


# SetInventoryPhysicalCountInput reconciles one observed physical quantity.
@dataclass(frozen=True, slots=True)
class SetInventoryPhysicalCountInput:
    # CatalogObjectID is the Square ITEM_VARIATION ID.
    catalog_object_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'catalogObjectId'})
    # LocationID identifies the location where the stock was counted.
    location_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'locationId'})
    # Quantity is a nonnegative decimal quantity string.
    quantity: str = ''
    # OccurredAt is the observation time in RFC3339 format, retained across retries.
    occurred_at: str = _dataclass_field(default='', metadata={'dex_json_name': 'occurredAt'})


setattr(SetInventoryPhysicalCountInput, '__module__', 'dex_connectors.square.models')


# ListLocationsInput selects the seller's locations without additional filters.
@dataclass(frozen=True, slots=True)
class ListLocationsInput:
    pass


setattr(ListLocationsInput, '__module__', 'dex_connectors.square.models')


# LocationList contains all seller locations returned by Square.
@dataclass(frozen=True, slots=True)
class LocationList:
    # Locations contains provider location fields, including IDs and status.
    locations: tuple[dict[str, Any] | None, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'locations', _replace_nil_slices(self.locations, 1))


LocationList.__annotations__['locations'] = tuple[dict[str, Any] | None, ...] | None
LocationList.__dataclass_fields__['locations'].type = tuple[dict[str, Any] | None, ...] | None
setattr(LocationList, '__module__', 'dex_connectors.square.models')


# GetLocationInput identifies one seller location.
@dataclass(frozen=True, slots=True)
class GetLocationInput:
    # LocationID is a Square location ID or `main` for the primary location.
    location_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'locationId'})


setattr(GetLocationInput, '__module__', 'dex_connectors.square.models')


# Location preserves the complete Square seller location response.
@dataclass(frozen=True, slots=True)
class Location:
    # Location contains the provider location fields.
    location: dict[str, Any] | None = None


setattr(Location, '__module__', 'dex_connectors.square.models')
