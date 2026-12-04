# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import CancelInvoiceInput as CancelInvoiceInput
from ._generated.models import CancelPaymentInput as CancelPaymentInput
from ._generated.models import CatalogObject as CatalogObject
from ._generated.models import CatalogPage as CatalogPage
from ._generated.models import CompletePaymentInput as CompletePaymentInput
from ._generated.models import CreateCustomerInput as CreateCustomerInput
from ._generated.models import CreateInvoiceInput as CreateInvoiceInput
from ._generated.models import CreateOrderInput as CreateOrderInput
from ._generated.models import CreatePaymentInput as CreatePaymentInput
from ._generated.models import Customer as Customer
from ._generated.models import CustomerPage as CustomerPage
from ._generated.models import DeleteCatalogObjectInput as DeleteCatalogObjectInput
from ._generated.models import DeleteCustomerInput as DeleteCustomerInput
from ._generated.models import DeletedCatalogObjects as DeletedCatalogObjects
from ._generated.models import DeletedCustomer as DeletedCustomer
from ._generated.models import DeletedInvoice as DeletedInvoice
from ._generated.models import DeleteInvoiceInput as DeleteInvoiceInput
from ._generated.models import GetCatalogObjectInput as GetCatalogObjectInput
from ._generated.models import GetCustomerInput as GetCustomerInput
from ._generated.models import GetInvoiceInput as GetInvoiceInput
from ._generated.models import GetLocationInput as GetLocationInput
from ._generated.models import GetOrderInput as GetOrderInput
from ._generated.models import (
    GetPaymentInput as GetPaymentInput,
)
from ._generated.models import GetRefundInput as GetRefundInput
from ._generated.models import InventoryCount as InventoryCount
from ._generated.models import InventoryCounts as InventoryCounts
from ._generated.models import Invoice as Invoice
from ._generated.models import InvoicePage as InvoicePage
from ._generated.models import ListCatalogObjectsInput as ListCatalogObjectsInput
from ._generated.models import ListCustomersInput as ListCustomersInput
from ._generated.models import ListInvoicesInput as ListInvoicesInput
from ._generated.models import ListLocationsInput as ListLocationsInput
from ._generated.models import (
    ListPaymentsInput as ListPaymentsInput,
)
from ._generated.models import ListRefundsInput as ListRefundsInput
from ._generated.models import Location as Location
from ._generated.models import LocationList as LocationList
from ._generated.models import (
    Money as Money,
)
from ._generated.models import Order as Order
from ._generated.models import OrderPage as OrderPage
from ._generated.models import (
    Payment as Payment,
)
from ._generated.models import PaymentPage as PaymentPage
from ._generated.models import PublishInvoiceInput as PublishInvoiceInput
from ._generated.models import Refund as Refund
from ._generated.models import RefundPage as RefundPage
from ._generated.models import RefundPaymentInput as RefundPaymentInput
from ._generated.models import RetrieveInventoryCountInput as RetrieveInventoryCountInput
from ._generated.models import SearchCatalogObjectsInput as SearchCatalogObjectsInput
from ._generated.models import SearchCustomersInput as SearchCustomersInput
from ._generated.models import SearchOrdersInput as SearchOrdersInput
from ._generated.models import SetInventoryPhysicalCountInput as SetInventoryPhysicalCountInput
from ._generated.models import UpdateCustomerInput as UpdateCustomerInput
from ._generated.models import UpdateInvoiceInput as UpdateInvoiceInput
from ._generated.models import UpdateOrderInput as UpdateOrderInput
from ._generated.models import UpdatePaymentInput as UpdatePaymentInput
from ._generated.models import UpsertCatalogObjectInput as UpsertCatalogObjectInput

PaymentPage.__doc__ = "One page of payments; cursor is blank on the last page."

ListPaymentsInput.__doc__ = "Cursor from the previous page; blank reads the first page."
GetPaymentInput.__doc__ = "Square payment ID."
Money.__doc__ = "Amount in the currency's smallest unit, such as cents, and its ISO 4217 code."
Payment.__doc__ = "Square payment identity, status such as COMPLETED, and amount."
