# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CustomerProfile, DisputeEvidenceProfile, DisputeProfile, DisputesPage, GetCustomerInput, GetDisputeInput, GetPaymentMethodInput, GetRefundInput, GetTransactionInput, PaymentMethodProfile, RefundProfile, SearchDisputesInput, SearchTransactionsInput, TransactionProfile, TransactionsPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_CUSTOMER_DEFINITION, GET_DISPUTE_DEFINITION, GET_PAYMENT_METHOD_DEFINITION, GET_REFUND_DEFINITION, GET_TRANSACTION_DEFINITION, INVALID_RESPONSE, NOT_FOUND, PROVIDER_REJECTED, SEARCHED, SEARCH_DISPUTES_DEFINITION, SEARCH_TRANSACTIONS_DEFINITION

def get_dispute_found(value: DisputeProfile, failure: Failure | None = None) -> Case[DisputeProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_dispute_found, '__module__', "dex_connectors.braintree.braintreemock")

def get_dispute_not_found(value: DisputeProfile, failure: Failure | None = None) -> Case[DisputeProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_dispute_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def get_dispute_provider_rejected(value: DisputeProfile, failure: Failure | None = None) -> Case[DisputeProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_dispute_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def get_dispute_invalid_response(value: DisputeProfile, failure: Failure | None = None) -> Case[DisputeProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_dispute_invalid_response, '__module__', "dex_connectors.braintree.braintreemock")

def get_dispute_defect(value: DisputeProfile, failure: Failure | None = None) -> Case[DisputeProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_dispute_defect, '__module__', "dex_connectors.braintree.braintreemock")

def get_dispute_retry(failure: Failure, after_seconds: float = 0) -> Case[DisputeProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_dispute_retry, '__module__', "dex_connectors.braintree.braintreemock")

def get_dispute_found_default() -> Case[DisputeProfile]:
    return Case.branch_result(FOUND, DisputeProfile(id='dispute-1', status='OPEN'))

setattr(get_dispute_found_default, '__module__', "dex_connectors.braintree.braintreemock")

def search_disputes_searched(value: DisputesPage, failure: Failure | None = None) -> Case[DisputesPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_disputes_searched, '__module__', "dex_connectors.braintree.braintreemock")

def search_disputes_not_found(value: DisputesPage, failure: Failure | None = None) -> Case[DisputesPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(search_disputes_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def search_disputes_provider_rejected(value: DisputesPage, failure: Failure | None = None) -> Case[DisputesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_disputes_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def search_disputes_invalid_response(value: DisputesPage, failure: Failure | None = None) -> Case[DisputesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_disputes_invalid_response, '__module__', "dex_connectors.braintree.braintreemock")

def search_disputes_defect(value: DisputesPage, failure: Failure | None = None) -> Case[DisputesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_disputes_defect, '__module__', "dex_connectors.braintree.braintreemock")

def search_disputes_retry(failure: Failure, after_seconds: float = 0) -> Case[DisputesPage]:
    return Case.retry(failure, after_seconds)

setattr(search_disputes_retry, '__module__', "dex_connectors.braintree.braintreemock")

def search_disputes_searched_default() -> Case[DisputesPage]:
    return Case.branch_result(SEARCHED, DisputesPage(disputes=(DisputeProfile(id='dispute-1', status='OPEN'),), has_next_page=False))

setattr(search_disputes_searched_default, '__module__', "dex_connectors.braintree.braintreemock")

def search_transactions_searched(value: TransactionsPage, failure: Failure | None = None) -> Case[TransactionsPage]:
    return Case.branch_result(SEARCHED, value, failure)

setattr(search_transactions_searched, '__module__', "dex_connectors.braintree.braintreemock")

def search_transactions_not_found(value: TransactionsPage, failure: Failure | None = None) -> Case[TransactionsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(search_transactions_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def search_transactions_provider_rejected(value: TransactionsPage, failure: Failure | None = None) -> Case[TransactionsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_transactions_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def search_transactions_invalid_response(value: TransactionsPage, failure: Failure | None = None) -> Case[TransactionsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_transactions_invalid_response, '__module__', "dex_connectors.braintree.braintreemock")

def search_transactions_defect(value: TransactionsPage, failure: Failure | None = None) -> Case[TransactionsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_transactions_defect, '__module__', "dex_connectors.braintree.braintreemock")

def search_transactions_retry(failure: Failure, after_seconds: float = 0) -> Case[TransactionsPage]:
    return Case.retry(failure, after_seconds)

setattr(search_transactions_retry, '__module__', "dex_connectors.braintree.braintreemock")

def search_transactions_searched_default() -> Case[TransactionsPage]:
    return Case.branch_result(SEARCHED, TransactionsPage(transactions=(TransactionProfile(id='txn-1', status='SETTLED'),), has_next_page=False))

setattr(search_transactions_searched_default, '__module__', "dex_connectors.braintree.braintreemock")

def get_customer_found(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_customer_found, '__module__', "dex_connectors.braintree.braintreemock")

def get_customer_not_found(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_customer_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def get_customer_provider_rejected(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_customer_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def get_customer_invalid_response(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_customer_invalid_response, '__module__', "dex_connectors.braintree.braintreemock")

def get_customer_defect(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_customer_defect, '__module__', "dex_connectors.braintree.braintreemock")

def get_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_customer_retry, '__module__', "dex_connectors.braintree.braintreemock")

def get_customer_found_default() -> Case[CustomerProfile]:
    return Case.branch_result(FOUND, CustomerProfile(id='customer-1', first_name='Ada', last_name='Lovelace', email='ada@example.com'))

setattr(get_customer_found_default, '__module__', "dex_connectors.braintree.braintreemock")

def get_payment_method_found(value: PaymentMethodProfile, failure: Failure | None = None) -> Case[PaymentMethodProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_payment_method_found, '__module__', "dex_connectors.braintree.braintreemock")

def get_payment_method_not_found(value: PaymentMethodProfile, failure: Failure | None = None) -> Case[PaymentMethodProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_payment_method_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def get_payment_method_provider_rejected(value: PaymentMethodProfile, failure: Failure | None = None) -> Case[PaymentMethodProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_payment_method_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def get_payment_method_invalid_response(value: PaymentMethodProfile, failure: Failure | None = None) -> Case[PaymentMethodProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_payment_method_invalid_response, '__module__', "dex_connectors.braintree.braintreemock")

def get_payment_method_defect(value: PaymentMethodProfile, failure: Failure | None = None) -> Case[PaymentMethodProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_payment_method_defect, '__module__', "dex_connectors.braintree.braintreemock")

def get_payment_method_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentMethodProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_payment_method_retry, '__module__', "dex_connectors.braintree.braintreemock")

def get_payment_method_found_default() -> Case[PaymentMethodProfile]:
    return Case.branch_result(FOUND, PaymentMethodProfile(id='payment-method-1', usage='MULTI_USE'))

setattr(get_payment_method_found_default, '__module__', "dex_connectors.braintree.braintreemock")

def get_refund_found(value: RefundProfile, failure: Failure | None = None) -> Case[RefundProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_refund_found, '__module__', "dex_connectors.braintree.braintreemock")

def get_refund_not_found(value: RefundProfile, failure: Failure | None = None) -> Case[RefundProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_refund_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def get_refund_provider_rejected(value: RefundProfile, failure: Failure | None = None) -> Case[RefundProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_refund_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def get_refund_invalid_response(value: RefundProfile, failure: Failure | None = None) -> Case[RefundProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_refund_invalid_response, '__module__', "dex_connectors.braintree.braintreemock")

def get_refund_defect(value: RefundProfile, failure: Failure | None = None) -> Case[RefundProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_refund_defect, '__module__', "dex_connectors.braintree.braintreemock")

def get_refund_retry(failure: Failure, after_seconds: float = 0) -> Case[RefundProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_refund_retry, '__module__', "dex_connectors.braintree.braintreemock")

def get_refund_found_default() -> Case[RefundProfile]:
    return Case.branch_result(FOUND, RefundProfile(id='refund-1', status='SETTLED'))

setattr(get_refund_found_default, '__module__', "dex_connectors.braintree.braintreemock")

def get_transaction_found(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_transaction_found, '__module__', "dex_connectors.braintree.braintreemock")

def get_transaction_not_found(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_transaction_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def get_transaction_provider_rejected(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_transaction_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def get_transaction_invalid_response(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_transaction_invalid_response, '__module__', "dex_connectors.braintree.braintreemock")

def get_transaction_defect(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_transaction_defect, '__module__', "dex_connectors.braintree.braintreemock")

def get_transaction_retry(failure: Failure, after_seconds: float = 0) -> Case[TransactionProfile]:
    return Case.retry(failure, after_seconds)

setattr(get_transaction_retry, '__module__', "dex_connectors.braintree.braintreemock")

def get_transaction_found_default() -> Case[TransactionProfile]:
    return Case.branch_result(FOUND, TransactionProfile(id='txn-1', status='SETTLED'))

setattr(get_transaction_found_default, '__module__', "dex_connectors.braintree.braintreemock")


class Mock:

    def __init__(self, connection_name: str = "braintree") -> None:
        self.get_dispute_script: Query[GetDisputeInput, DisputeProfile] = Query(GET_DISPUTE_DEFINITION)
        self.get_dispute_script.default(get_dispute_found_default())
        self.search_disputes_script: Query[SearchDisputesInput, DisputesPage] = Query(SEARCH_DISPUTES_DEFINITION)
        self.search_disputes_script.default(search_disputes_searched_default())
        self.search_transactions_script: Query[SearchTransactionsInput, TransactionsPage] = Query(SEARCH_TRANSACTIONS_DEFINITION)
        self.search_transactions_script.default(search_transactions_searched_default())
        self.get_customer_script: Query[GetCustomerInput, CustomerProfile] = Query(GET_CUSTOMER_DEFINITION)
        self.get_customer_script.default(get_customer_found_default())
        self.get_payment_method_script: Query[GetPaymentMethodInput, PaymentMethodProfile] = Query(GET_PAYMENT_METHOD_DEFINITION)
        self.get_payment_method_script.default(get_payment_method_found_default())
        self.get_refund_script: Query[GetRefundInput, RefundProfile] = Query(GET_REFUND_DEFINITION)
        self.get_refund_script.default(get_refund_found_default())
        self.get_transaction_script: Query[GetTransactionInput, TransactionProfile] = Query(GET_TRANSACTION_DEFINITION)
        self.get_transaction_script.default(get_transaction_found_default())
        self._connection = new_connection_with_operations(
            get_dispute=self.get_dispute_script,
            search_disputes=self.search_disputes_script,
            search_transactions=self.search_transactions_script,
            get_customer=self.get_customer_script,
            get_payment_method=self.get_payment_method_script,
            get_refund=self.get_refund_script,
            get_transaction=self.get_transaction_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.braintree.braintreemock")

__all__ = [
    "Mock",
    "get_dispute_found",
    "get_dispute_not_found",
    "get_dispute_provider_rejected",
    "get_dispute_invalid_response",
    "get_dispute_defect",
    "get_dispute_retry",
    "get_dispute_found_default",
    "search_disputes_searched",
    "search_disputes_not_found",
    "search_disputes_provider_rejected",
    "search_disputes_invalid_response",
    "search_disputes_defect",
    "search_disputes_retry",
    "search_disputes_searched_default",
    "search_transactions_searched",
    "search_transactions_not_found",
    "search_transactions_provider_rejected",
    "search_transactions_invalid_response",
    "search_transactions_defect",
    "search_transactions_retry",
    "search_transactions_searched_default",
    "get_customer_found",
    "get_customer_not_found",
    "get_customer_provider_rejected",
    "get_customer_invalid_response",
    "get_customer_defect",
    "get_customer_retry",
    "get_customer_found_default",
    "get_payment_method_found",
    "get_payment_method_not_found",
    "get_payment_method_provider_rejected",
    "get_payment_method_invalid_response",
    "get_payment_method_defect",
    "get_payment_method_retry",
    "get_payment_method_found_default",
    "get_refund_found",
    "get_refund_not_found",
    "get_refund_provider_rejected",
    "get_refund_invalid_response",
    "get_refund_defect",
    "get_refund_retry",
    "get_refund_found_default",
    "get_transaction_found",
    "get_transaction_not_found",
    "get_transaction_provider_rejected",
    "get_transaction_invalid_response",
    "get_transaction_defect",
    "get_transaction_retry",
    "get_transaction_found_default",
]
