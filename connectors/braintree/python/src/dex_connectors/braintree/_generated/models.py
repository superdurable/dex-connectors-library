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


# GetDisputeInput identifies one GraphQL dispute.
@dataclass(frozen=True, slots=True)
class GetDisputeInput:
    # DisputeID is the GraphQL ID, not the Control Panel case number.
    dispute_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'disputeId'})


setattr(GetDisputeInput, '__module__', 'dex_connectors.braintree.models')


# DisputeEvidenceProfile identifies one evidence record without file contents.
@dataclass(frozen=True, slots=True)
class DisputeEvidenceProfile:
    # ID is the GraphQL evidence ID.
    id: str = ''
    # Category is the provider evidence category.
    category: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Content is text evidence; file evidence does not expose content.
    content: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(DisputeEvidenceProfile, '__module__', 'dex_connectors.braintree.models')


# DisputeProfile shows a dispute's status and evidence identifiers.
@dataclass(frozen=True, slots=True)
class DisputeProfile:
    # ID is the GraphQL dispute ID.
    id: str = ''
    # Status is the current dispute status.
    status: str = ''
    # ReplyByDate is the provider deadline, when supplied.
    reply_by_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'replyByDate', 'dex_json_omit_default': True})
    # Evidence lists attached evidence; text content may contain personal data.
    evidence: tuple[DisputeEvidenceProfile, ...] = _dataclass_field(default=(), metadata={'dex_json_omit_default': True})


setattr(DisputeProfile, '__module__', 'dex_connectors.braintree.models')


# SearchDisputesInput filters by exact dispute ID or status.
@dataclass(frozen=True, slots=True)
class SearchDisputesInput:
    # DisputeID is an optional exact GraphQL ID.
    dispute_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'disputeId', 'dex_json_omit_default': True})
    # Status is an optional DisputeStatus enum such as OPEN.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # First is 1 through 100; zero uses 50.
    first: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the previous page's end cursor.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SearchDisputesInput, '__module__', 'dex_connectors.braintree.models')


# DisputesPage contains one provider search page.
@dataclass(frozen=True, slots=True)
class DisputesPage:
    # Disputes are the matching dispute profiles.
    disputes: tuple[DisputeProfile, ...] = ()
    # HasNextPage indicates another page.
    has_next_page: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasNextPage'})
    # EndCursor is used as After on the next request.
    end_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'endCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'disputes', _replace_nil_slices(self.disputes, 1))


DisputesPage.__annotations__['disputes'] = tuple[DisputeProfile, ...] | None
DisputesPage.__dataclass_fields__['disputes'].type = tuple[DisputeProfile, ...] | None
setattr(DisputesPage, '__module__', 'dex_connectors.braintree.models')


# SearchTransactionsInput filters by exact GraphQL transaction or order ID.
@dataclass(frozen=True, slots=True)
class SearchTransactionsInput:
    # TransactionID is an optional exact GraphQL ID.
    transaction_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'transactionId', 'dex_json_omit_default': True})
    # OrderID is an optional exact merchant order ID.
    order_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'orderId', 'dex_json_omit_default': True})
    # First is the page size from 1 through 100; zero uses 50.
    first: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # After is the previous page's end cursor; blank starts at the first page.
    after: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(SearchTransactionsInput, '__module__', 'dex_connectors.braintree.models')


# TransactionProfile contains a transaction's ID and current payment status.
@dataclass(frozen=True, slots=True)
class TransactionProfile:
    # ID is the Braintree GraphQL transaction ID.
    id: str = ''
    # Status is the Braintree PaymentStatus enum value.
    status: str = ''


setattr(TransactionProfile, '__module__', 'dex_connectors.braintree.models')


# TransactionsPage contains one Braintree search result page.
@dataclass(frozen=True, slots=True)
class TransactionsPage:
    # Transactions contains the matching transaction profiles.
    transactions: tuple[TransactionProfile, ...] = ()
    # HasNextPage indicates another provider page.
    has_next_page: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'hasNextPage'})
    # EndCursor is passed as After for the next page.
    end_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'endCursor', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'transactions', _replace_nil_slices(self.transactions, 1))


TransactionsPage.__annotations__['transactions'] = tuple[TransactionProfile, ...] | None
TransactionsPage.__dataclass_fields__['transactions'].type = tuple[TransactionProfile, ...] | None
setattr(TransactionsPage, '__module__', 'dex_connectors.braintree.models')


# GetCustomerInput identifies a customer by its GraphQL ID.
@dataclass(frozen=True, slots=True)
class GetCustomerInput:
    # CustomerID is a GraphQL ID, not a legacy SDK ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})


setattr(GetCustomerInput, '__module__', 'dex_connectors.braintree.models')


# CustomerProfile contains a Braintree customer's contact identity.
@dataclass(frozen=True, slots=True)
class CustomerProfile:
    # ID is the GraphQL customer ID.
    id: str = ''
    # FirstName is the customer's given name, when supplied.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the customer's family name, when supplied.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # Email is the customer's email, when supplied.
    email: str = ''


setattr(CustomerProfile, '__module__', 'dex_connectors.braintree.models')


# GetPaymentMethodInput identifies a payment method by its GraphQL ID.
@dataclass(frozen=True, slots=True)
class GetPaymentMethodInput:
    # PaymentMethodID is a GraphQL ID, not a legacy SDK ID.
    payment_method_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'paymentMethodId'})


setattr(GetPaymentMethodInput, '__module__', 'dex_connectors.braintree.models')


# PaymentMethodProfile contains a payment method's ID and usage.
@dataclass(frozen=True, slots=True)
class PaymentMethodProfile:
    # ID is the GraphQL payment method ID.
    id: str = ''
    # Usage is SINGLE_USE or MULTI_USE when supplied.
    usage: str = ''


setattr(PaymentMethodProfile, '__module__', 'dex_connectors.braintree.models')


# GetRefundInput identifies a refund by its GraphQL ID.
@dataclass(frozen=True, slots=True)
class GetRefundInput:
    # RefundID is a GraphQL ID, not a legacy SDK ID.
    refund_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'refundId'})


setattr(GetRefundInput, '__module__', 'dex_connectors.braintree.models')


# RefundProfile contains a refund's ID and status.
@dataclass(frozen=True, slots=True)
class RefundProfile:
    # ID is the GraphQL refund ID.
    id: str = ''
    # Status is the current PaymentStatus when supplied.
    status: str = ''


setattr(RefundProfile, '__module__', 'dex_connectors.braintree.models')


# GetTransactionInput selects one Braintree GraphQL node by ID.
@dataclass(frozen=True, slots=True)
class GetTransactionInput:
    # TransactionID is the GraphQL transaction ID, not a legacy SDK ID.
    transaction_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'transactionId'})


setattr(GetTransactionInput, '__module__', 'dex_connectors.braintree.models')
