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


# ListTransactionsInput selects a PayPal transaction window and page.
@dataclass(frozen=True, slots=True)
class ListTransactionsInput:
    # StartDate is the inclusive RFC 3339 window start.
    start_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'startDate'})
    # EndDate is the inclusive RFC 3339 window end.
    end_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'endDate'})
    # Page is the one-based page number; zero selects page one.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListTransactionsInput, '__module__', 'dex_connectors.paypal.models')


# TransactionAmount is the decimal amount and ISO currency.
@dataclass(frozen=True, slots=True)
class TransactionAmount:
    # CurrencyCode is the ISO currency code.
    currency_code: str = ''
    # Value is the decimal amount.
    value: str = ''


setattr(TransactionAmount, '__module__', 'dex_connectors.paypal.models')


# TransactionInfo is the transaction ID, status, and amount.
@dataclass(frozen=True, slots=True)
class TransactionInfo:
    # TransactionID is the PayPal transaction ID.
    transaction_id: str = ''
    # TransactionStatus is the PayPal status code.
    transaction_status: str = ''
    # TransactionAmount is the transaction amount.
    transaction_amount: TransactionAmount = _dataclass_field(default_factory=TransactionAmount)


setattr(TransactionInfo, '__module__', 'dex_connectors.paypal.models')


# TransactionDetail contains the non-secret transaction summary.
@dataclass(frozen=True, slots=True)
class TransactionDetail:
    # TransactionInfo contains the provider transaction summary.
    transaction_info: TransactionInfo = _dataclass_field(default_factory=TransactionInfo)


setattr(TransactionDetail, '__module__', 'dex_connectors.paypal.models')


# TransactionPage is one PayPal transaction search page.
@dataclass(frozen=True, slots=True)
class TransactionPage:
    # TransactionDetails contains transactions, possibly none.
    transaction_details: tuple[TransactionDetail, ...] = ()
    # Page is the one-based page number.
    page: int = 0
    # TotalPages is the provider's count of pages.
    total_pages: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'transaction_details', _replace_nil_slices(self.transaction_details, 1))


TransactionPage.__annotations__['transaction_details'] = tuple[TransactionDetail, ...] | None
TransactionPage.__dataclass_fields__['transaction_details'].type = tuple[TransactionDetail, ...] | None
setattr(TransactionPage, '__module__', 'dex_connectors.paypal.models')


# GetOrderInput identifies one PayPal checkout order.
@dataclass(frozen=True, slots=True)
class GetOrderInput:
    # OrderID is the PayPal checkout order ID.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId'})


setattr(GetOrderInput, '__module__', 'dex_connectors.paypal.models')


# Order is a minimal PayPal checkout order summary.
@dataclass(frozen=True, slots=True)
class Order:
    # ID is the PayPal order ID.
    id: str = ''
    # Status is the PayPal order state.
    status: str = ''


setattr(Order, '__module__', 'dex_connectors.paypal.models')


# GetPayoutBatchInput identifies one payout batch and optional item page.
@dataclass(frozen=True, slots=True)
class GetPayoutBatchInput:
    # BatchID is the PayPal payout batch ID.
    batch_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'batchId'})
    # Page is the one-based item page; zero uses PayPal's first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(GetPayoutBatchInput, '__module__', 'dex_connectors.paypal.models')


# PayoutBatchHeader summarizes a PayPal payout batch.
@dataclass(frozen=True, slots=True)
class PayoutBatchHeader:
    # PayoutBatchID is PayPal's batch ID.
    payout_batch_id: str = ''
    # BatchStatus is PayPal's current batch state.
    batch_status: str = ''


setattr(PayoutBatchHeader, '__module__', 'dex_connectors.paypal.models')


# PayoutItem summarizes a PayPal payout item.
@dataclass(frozen=True, slots=True)
class PayoutItem:
    # PayoutItemID is PayPal's item ID.
    payout_item_id: str = ''
    # TransactionStatus is PayPal's current item state.
    transaction_status: str = ''
    # PayoutBatchID is the parent payout batch ID.
    payout_batch_id: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(PayoutItem, '__module__', 'dex_connectors.paypal.models')


# PayoutBatch contains batch status and an optional item page.
@dataclass(frozen=True, slots=True)
class PayoutBatch:
    # BatchHeader contains the batch ID and status.
    batch_header: PayoutBatchHeader = _dataclass_field(default_factory=PayoutBatchHeader)
    # Items is the returned page of payout items.
    items: tuple[PayoutItem, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})
    # TotalPages is the number of available item pages.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(PayoutBatch, '__module__', 'dex_connectors.paypal.models')


# GetPayoutItemInput identifies one payout item.
@dataclass(frozen=True, slots=True)
class GetPayoutItemInput:
    # ItemID is the PayPal payout item ID.
    item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'itemId'})


setattr(GetPayoutItemInput, '__module__', 'dex_connectors.paypal.models')


# PayoutAmount is a decimal monetary amount and ISO currency code.
@dataclass(frozen=True, slots=True)
class PayoutAmount:
    # Currency is the three-letter ISO currency code.
    currency: str = ''
    # Value is a positive decimal amount in that currency's units.
    value: str = ''


setattr(PayoutAmount, '__module__', 'dex_connectors.paypal.models')


# PayoutRecipient identifies a recipient and amount.
@dataclass(frozen=True, slots=True)
class PayoutRecipient:
    # RecipientType is EMAIL, PHONE, or PAYPAL_ID.
    recipient_type: str = ''
    # Receiver is the email, phone number, or PayPal account ID.
    receiver: str = ''
    # Amount is the payout amount.
    amount: PayoutAmount = _dataclass_field(default_factory=PayoutAmount)
    # SenderItemID is an optional caller tracking ID.
    sender_item_id: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(PayoutRecipient, '__module__', 'dex_connectors.paypal.models')


# CreatePayoutBatchInput contains the items sent as one payout batch.
@dataclass(frozen=True, slots=True)
class CreatePayoutBatchInput:
    # EmailSubject is the subject of recipient notifications.
    email_subject: str = _dataclass_field(default='', metadata={'dex_json_name': 'emailSubject'})
    # Items contains one or more payout recipients.
    items: tuple[PayoutRecipient, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'items', _replace_nil_slices(self.items, 1))


CreatePayoutBatchInput.__annotations__['items'] = tuple[PayoutRecipient, ...] | None
CreatePayoutBatchInput.__dataclass_fields__['items'].type = tuple[PayoutRecipient, ...] | None
setattr(CreatePayoutBatchInput, '__module__', 'dex_connectors.paypal.models')


# CancelPayoutItemInput identifies an unclaimed payout item.
@dataclass(frozen=True, slots=True)
class CancelPayoutItemInput:
    # ItemID is the PayPal payout item ID.
    item_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'itemId'})


setattr(CancelPayoutItemInput, '__module__', 'dex_connectors.paypal.models')
