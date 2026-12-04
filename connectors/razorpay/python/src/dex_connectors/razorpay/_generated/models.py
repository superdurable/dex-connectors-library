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


# GetPaymentInput selects a payment by its non-secret Razorpay ID.
@dataclass(frozen=True, slots=True)
class GetPaymentInput:
    # PaymentID is a Razorpay payment ID prefixed pay_.
    payment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentId'})


setattr(GetPaymentInput, '__module__', 'dex_connectors.razorpay.models')


# PaymentStatus excludes customer identities and payment details.
@dataclass(frozen=True, slots=True)
class PaymentStatus:
    # ID is the Razorpay payment ID.
    id: str = ''
    # Status is a Razorpay payment state such as captured.
    status: str = ''
    # Amount is the positive payment amount in currency subunits.
    amount: int = 0
    # CurrencyCode is the payment's ISO 4217 currency.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})


setattr(PaymentStatus, '__module__', 'dex_connectors.razorpay.models')


# ListPaymentLinksInput optionally narrows the list to one merchant reference.
@dataclass(frozen=True, slots=True)
class ListPaymentLinksInput:
    # ReferenceID is an exact reference ID; blank lists all links within the response limit.
    reference_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'referenceId'})


setattr(ListPaymentLinksInput, '__module__', 'dex_connectors.razorpay.models')


# PaymentLinkSummary contains shareable link details without customer information.
@dataclass(frozen=True, slots=True)
class PaymentLinkSummary:
    # ID is the Razorpay standard payment link ID.
    id: str = ''
    # Status is the current link state.
    status: str = ''
    # Amount is the requested amount in currency subunits.
    amount: int = 0
    # CurrencyCode is the ISO 4217 currency code.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})
    # ReferenceID identifies the merchant's link request when present.
    reference_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'referenceId'})
    # ShortURL is the provider-hosted payment URL to share with a payer.
    short_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'shortUrl'})


setattr(PaymentLinkSummary, '__module__', 'dex_connectors.razorpay.models')


# PaymentLinkPage contains standard payment links returned by Razorpay.
@dataclass(frozen=True, slots=True)
class PaymentLinkPage:
    # Links contains only shareable link metadata.
    links: tuple[PaymentLinkSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'links', _replace_nil_slices(self.links, 1))


PaymentLinkPage.__annotations__['links'] = tuple[PaymentLinkSummary, ...] | None
PaymentLinkPage.__dataclass_fields__['links'].type = tuple[PaymentLinkSummary, ...] | None
setattr(PaymentLinkPage, '__module__', 'dex_connectors.razorpay.models')


# GetPaymentLinkInput selects a standard link by ID.
@dataclass(frozen=True, slots=True)
class GetPaymentLinkInput:
    # PaymentLinkID is the exact ID prefixed plink_.
    payment_link_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentLinkId'})


setattr(GetPaymentLinkInput, '__module__', 'dex_connectors.razorpay.models')


# CreatePaymentLinkInput supplies a standard link amount and currency.
@dataclass(frozen=True, slots=True)
class CreatePaymentLinkInput:
    # Amount is the positive requested amount in currency subunits.
    amount: int = 0
    # CurrencyCode is the uppercase ISO 4217 code.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})


setattr(CreatePaymentLinkInput, '__module__', 'dex_connectors.razorpay.models')


# CancelPaymentLinkInput selects an unpaid standard link to cancel.
@dataclass(frozen=True, slots=True)
class CancelPaymentLinkInput:
    # PaymentLinkID is the exact ID prefixed plink_.
    payment_link_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentLinkId'})


setattr(CancelPaymentLinkInput, '__module__', 'dex_connectors.razorpay.models')


# ListRefundsInput selects one bounded refund page.
@dataclass(frozen=True, slots=True)
class ListRefundsInput:
    # Count is the page size from 1 to 100.
    count: int = 0
    # Skip is the non-negative collection offset.
    skip: int = 0


setattr(ListRefundsInput, '__module__', 'dex_connectors.razorpay.models')


# RefundStatus contains refund identity and state without customer or bank details.
@dataclass(frozen=True, slots=True)
class RefundStatus:
    # ID is the Razorpay refund ID.
    id: str = ''
    # PaymentID identifies the refunded payment.
    payment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentId'})
    # Status is the refund state such as pending or processed.
    status: str = ''
    # Amount is the refund amount in currency subunits.
    amount: int = 0
    # CurrencyCode is the ISO 4217 currency code.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})


setattr(RefundStatus, '__module__', 'dex_connectors.razorpay.models')


# RefundPage contains selected refund statuses.
@dataclass(frozen=True, slots=True)
class RefundPage:
    # Refunds contains only safe refund fields.
    refunds: tuple[RefundStatus, ...] = ()
    # Count is the number of returned refunds.
    count: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'refunds', _replace_nil_slices(self.refunds, 1))


RefundPage.__annotations__['refunds'] = tuple[RefundStatus, ...] | None
RefundPage.__dataclass_fields__['refunds'].type = tuple[RefundStatus, ...] | None
setattr(RefundPage, '__module__', 'dex_connectors.razorpay.models')


# GetRefundInput selects a refund by its ID.
@dataclass(frozen=True, slots=True)
class GetRefundInput:
    # RefundID is the exact ID prefixed rfnd_.
    refund_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'refundId'})


setattr(GetRefundInput, '__module__', 'dex_connectors.razorpay.models')


# CreateNormalRefundInput identifies one captured payment and a positive refund amount.
@dataclass(frozen=True, slots=True)
class CreateNormalRefundInput:
    # PaymentID is the exact pay_ ID.
    payment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentId'})
    # Amount is the requested refund in currency subunits.
    amount: int = 0


setattr(CreateNormalRefundInput, '__module__', 'dex_connectors.razorpay.models')


# ListPaymentsInput selects one bounded page of payments.
@dataclass(frozen=True, slots=True)
class ListPaymentsInput:
    # Count is the page size from 1 to 100.
    count: int = 0
    # Skip is the non-negative collection offset.
    skip: int = 0


setattr(ListPaymentsInput, '__module__', 'dex_connectors.razorpay.models')


# PaymentPage contains selected safe fields from a payment collection.
@dataclass(frozen=True, slots=True)
class PaymentPage:
    # Payments contains only payment identity, status, amount, and currency.
    payments: tuple[PaymentStatus, ...] = ()
    # Count is the number of returned payments.
    count: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'payments', _replace_nil_slices(self.payments, 1))


PaymentPage.__annotations__['payments'] = tuple[PaymentStatus, ...] | None
PaymentPage.__dataclass_fields__['payments'].type = tuple[PaymentStatus, ...] | None
setattr(PaymentPage, '__module__', 'dex_connectors.razorpay.models')


# CapturePaymentInput names the authorized payment and full amount to capture.
@dataclass(frozen=True, slots=True)
class CapturePaymentInput:
    # PaymentID is the exact pay_ ID.
    payment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentId'})
    # Amount is the full authorized amount in currency subunits.
    amount: int = 0
    # CurrencyCode is the uppercase ISO 4217 code of the payment.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})


setattr(CapturePaymentInput, '__module__', 'dex_connectors.razorpay.models')


# ListOrdersInput selects a bounded page of orders.
@dataclass(frozen=True, slots=True)
class ListOrdersInput:
    # Count is the page size from 1 to 100.
    count: int = 0
    # Skip is the non-negative offset into the order collection.
    skip: int = 0


setattr(ListOrdersInput, '__module__', 'dex_connectors.razorpay.models')


# OrderSummary contains safe order metadata without customer information.
@dataclass(frozen=True, slots=True)
class OrderSummary:
    # ID is the Razorpay order ID.
    id: str = ''
    # Status is the current Razorpay order state.
    status: str = ''
    # Amount is the order amount in currency subunits.
    amount: int = 0
    # CurrencyCode is the ISO 4217 code.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})
    # Receipt is the request-specific identifier generated from the Dex Call ID.
    receipt: str = ''


setattr(OrderSummary, '__module__', 'dex_connectors.razorpay.models')


# OrderPage contains safe order summaries and a page item count.
@dataclass(frozen=True, slots=True)
class OrderPage:
    # Orders contains only order identity, state, amount, currency, and receipt.
    orders: tuple[OrderSummary, ...] = ()
    # Count is the number of returned orders.
    count: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'orders', _replace_nil_slices(self.orders, 1))


OrderPage.__annotations__['orders'] = tuple[OrderSummary, ...] | None
OrderPage.__dataclass_fields__['orders'].type = tuple[OrderSummary, ...] | None
setattr(OrderPage, '__module__', 'dex_connectors.razorpay.models')


# GetOrderInput selects a Razorpay order by its ID.
@dataclass(frozen=True, slots=True)
class GetOrderInput:
    # OrderID is the exact ID prefixed order_.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})


setattr(GetOrderInput, '__module__', 'dex_connectors.razorpay.models')


# CreateOrderInput specifies an order amount and ISO 4217 currency.
@dataclass(frozen=True, slots=True)
class CreateOrderInput:
    # Amount is the positive order amount in the currency's smallest subunit.
    amount: int = 0
    # CurrencyCode is a three-letter uppercase ISO 4217 code.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})


setattr(CreateOrderInput, '__module__', 'dex_connectors.razorpay.models')
