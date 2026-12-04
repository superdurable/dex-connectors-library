# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CancelPayoutItemInput, CreatePayoutBatchInput, GetOrderInput, GetPayoutBatchInput, GetPayoutItemInput, ListTransactionsInput, Order, PayoutAmount, PayoutBatch, PayoutBatchHeader, PayoutItem, PayoutRecipient, TransactionAmount, TransactionDetail, TransactionInfo, TransactionPage
from .definitions import CONNECTOR_ID, CANCELED, CANCEL_PAYOUT_ITEM_DEFINITION, CREATED, CREATE_PAYOUT_BATCH_DEFINITION, DEFECT, FOUND, GET_ORDER_DEFINITION, GET_PAYOUT_BATCH_DEFINITION, GET_PAYOUT_ITEM_DEFINITION, INVALID_RESPONSE, LISTED, LIST_TRANSACTIONS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def list_transactions_listed(value: TransactionPage, failure: Failure | None = None) -> Case[TransactionPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_transactions_listed, '__module__', "dex_connectors.paypal.paypalmock")

def list_transactions_not_found(value: TransactionPage, failure: Failure | None = None) -> Case[TransactionPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_transactions_not_found, '__module__', "dex_connectors.paypal.paypalmock")

def list_transactions_provider_rejected(value: TransactionPage, failure: Failure | None = None) -> Case[TransactionPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_transactions_provider_rejected, '__module__', "dex_connectors.paypal.paypalmock")

def list_transactions_invalid_response(value: TransactionPage, failure: Failure | None = None) -> Case[TransactionPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_transactions_invalid_response, '__module__', "dex_connectors.paypal.paypalmock")

def list_transactions_defect(value: TransactionPage, failure: Failure | None = None) -> Case[TransactionPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_transactions_defect, '__module__', "dex_connectors.paypal.paypalmock")

def list_transactions_retry(failure: Failure, after_seconds: float = 0) -> Case[TransactionPage]:
    return Case.retry(failure, after_seconds)

setattr(list_transactions_retry, '__module__', "dex_connectors.paypal.paypalmock")

def list_transactions_default_answer() -> Case[TransactionPage]:
    return Case.branch_result(LISTED, TransactionPage(transaction_details=(TransactionDetail(transaction_info=TransactionInfo(transaction_id='TXN101', transaction_status='S', transaction_amount=TransactionAmount(currency_code='USD', value='29.00'))),), page=1, total_pages=1))

setattr(list_transactions_default_answer, '__module__', "dex_connectors.paypal.paypalmock")

def get_order_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_order_found, '__module__', "dex_connectors.paypal.paypalmock")

def get_order_not_found(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_order_not_found, '__module__', "dex_connectors.paypal.paypalmock")

def get_order_provider_rejected(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_order_provider_rejected, '__module__', "dex_connectors.paypal.paypalmock")

def get_order_invalid_response(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_order_invalid_response, '__module__', "dex_connectors.paypal.paypalmock")

def get_order_defect(value: Order, failure: Failure | None = None) -> Case[Order]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_order_defect, '__module__', "dex_connectors.paypal.paypalmock")

def get_order_retry(failure: Failure, after_seconds: float = 0) -> Case[Order]:
    return Case.retry(failure, after_seconds)

setattr(get_order_retry, '__module__', "dex_connectors.paypal.paypalmock")

def get_order_default_answer() -> Case[Order]:
    return Case.branch_result(FOUND, Order(id='ORDER101', status='COMPLETED'))

setattr(get_order_default_answer, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_batch_found(value: PayoutBatch, failure: Failure | None = None) -> Case[PayoutBatch]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_payout_batch_found, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_batch_not_found(value: PayoutBatch, failure: Failure | None = None) -> Case[PayoutBatch]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_payout_batch_not_found, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_batch_provider_rejected(value: PayoutBatch, failure: Failure | None = None) -> Case[PayoutBatch]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_payout_batch_provider_rejected, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_batch_invalid_response(value: PayoutBatch, failure: Failure | None = None) -> Case[PayoutBatch]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_payout_batch_invalid_response, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_batch_defect(value: PayoutBatch, failure: Failure | None = None) -> Case[PayoutBatch]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_payout_batch_defect, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_batch_retry(failure: Failure, after_seconds: float = 0) -> Case[PayoutBatch]:
    return Case.retry(failure, after_seconds)

setattr(get_payout_batch_retry, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_batch_default_answer() -> Case[PayoutBatch]:
    return Case.branch_result(FOUND, PayoutBatch(batch_header=PayoutBatchHeader(payout_batch_id='BATCH101', batch_status='SUCCESS'), items=()))

setattr(get_payout_batch_default_answer, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_item_found(value: PayoutItem, failure: Failure | None = None) -> Case[PayoutItem]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_payout_item_found, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_item_not_found(value: PayoutItem, failure: Failure | None = None) -> Case[PayoutItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_payout_item_not_found, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_item_provider_rejected(value: PayoutItem, failure: Failure | None = None) -> Case[PayoutItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_payout_item_provider_rejected, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_item_invalid_response(value: PayoutItem, failure: Failure | None = None) -> Case[PayoutItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_payout_item_invalid_response, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_item_defect(value: PayoutItem, failure: Failure | None = None) -> Case[PayoutItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_payout_item_defect, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_item_retry(failure: Failure, after_seconds: float = 0) -> Case[PayoutItem]:
    return Case.retry(failure, after_seconds)

setattr(get_payout_item_retry, '__module__', "dex_connectors.paypal.paypalmock")

def get_payout_item_default_answer() -> Case[PayoutItem]:
    return Case.branch_result(FOUND, PayoutItem(payout_item_id='ITEM101', transaction_status='SUCCESS'))

setattr(get_payout_item_default_answer, '__module__', "dex_connectors.paypal.paypalmock")

def create_payout_batch_created(value: PayoutBatch, failure: Failure | None = None) -> Case[PayoutBatch]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_payout_batch_created, '__module__', "dex_connectors.paypal.paypalmock")

def create_payout_batch_provider_rejected(value: PayoutBatch, failure: Failure | None = None) -> Case[PayoutBatch]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_payout_batch_provider_rejected, '__module__', "dex_connectors.paypal.paypalmock")

def create_payout_batch_invalid_response(value: PayoutBatch, failure: Failure | None = None) -> Case[PayoutBatch]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_payout_batch_invalid_response, '__module__', "dex_connectors.paypal.paypalmock")

def create_payout_batch_defect(value: PayoutBatch, failure: Failure | None = None) -> Case[PayoutBatch]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_payout_batch_defect, '__module__', "dex_connectors.paypal.paypalmock")

def create_payout_batch_retry(failure: Failure, after_seconds: float = 0) -> Case[PayoutBatch]:
    return Case.retry(failure, after_seconds)

setattr(create_payout_batch_retry, '__module__', "dex_connectors.paypal.paypalmock")

def create_payout_batch_default_answer() -> Case[PayoutBatch]:
    return Case.branch_result(CREATED, PayoutBatch(batch_header=PayoutBatchHeader(payout_batch_id='BATCH101', batch_status='PENDING')))

setattr(create_payout_batch_default_answer, '__module__', "dex_connectors.paypal.paypalmock")

def cancel_payout_item_canceled(value: PayoutItem, failure: Failure | None = None) -> Case[PayoutItem]:
    return Case.branch_result(CANCELED, value, failure)

setattr(cancel_payout_item_canceled, '__module__', "dex_connectors.paypal.paypalmock")

def cancel_payout_item_not_found(value: PayoutItem, failure: Failure | None = None) -> Case[PayoutItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(cancel_payout_item_not_found, '__module__', "dex_connectors.paypal.paypalmock")

def cancel_payout_item_provider_rejected(value: PayoutItem, failure: Failure | None = None) -> Case[PayoutItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_payout_item_provider_rejected, '__module__', "dex_connectors.paypal.paypalmock")

def cancel_payout_item_invalid_response(value: PayoutItem, failure: Failure | None = None) -> Case[PayoutItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(cancel_payout_item_invalid_response, '__module__', "dex_connectors.paypal.paypalmock")

def cancel_payout_item_defect(value: PayoutItem, failure: Failure | None = None) -> Case[PayoutItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_payout_item_defect, '__module__', "dex_connectors.paypal.paypalmock")

def cancel_payout_item_retry(failure: Failure, after_seconds: float = 0) -> Case[PayoutItem]:
    return Case.retry(failure, after_seconds)

setattr(cancel_payout_item_retry, '__module__', "dex_connectors.paypal.paypalmock")

def cancel_payout_item_default_answer() -> Case[PayoutItem]:
    return Case.branch_result(CANCELED, PayoutItem(payout_item_id='ITEM101', transaction_status='RETURNED'))

setattr(cancel_payout_item_default_answer, '__module__', "dex_connectors.paypal.paypalmock")


class Mock:

    def __init__(self, connection_name: str = "paypal") -> None:
        self.list_transactions_script: Query[ListTransactionsInput, TransactionPage] = Query(LIST_TRANSACTIONS_DEFINITION)
        self.list_transactions_script.default(list_transactions_default_answer())
        self.get_order_script: Query[GetOrderInput, Order] = Query(GET_ORDER_DEFINITION)
        self.get_order_script.default(get_order_default_answer())
        self.get_payout_batch_script: Query[GetPayoutBatchInput, PayoutBatch] = Query(GET_PAYOUT_BATCH_DEFINITION)
        self.get_payout_batch_script.default(get_payout_batch_default_answer())
        self.get_payout_item_script: Query[GetPayoutItemInput, PayoutItem] = Query(GET_PAYOUT_ITEM_DEFINITION)
        self.get_payout_item_script.default(get_payout_item_default_answer())
        self.create_payout_batch_script: Mutation[CreatePayoutBatchInput, PayoutBatch] = Mutation(CREATE_PAYOUT_BATCH_DEFINITION)
        self.create_payout_batch_script.default(create_payout_batch_default_answer())
        self.cancel_payout_item_script: Mutation[CancelPayoutItemInput, PayoutItem] = Mutation(CANCEL_PAYOUT_ITEM_DEFINITION)
        self.cancel_payout_item_script.default(cancel_payout_item_default_answer())
        self._connection = new_connection_with_operations(
            list_transactions=self.list_transactions_script,
            get_order=self.get_order_script,
            get_payout_batch=self.get_payout_batch_script,
            get_payout_item=self.get_payout_item_script,
            create_payout_batch=self.create_payout_batch_script,
            cancel_payout_item=self.cancel_payout_item_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.paypal.paypalmock")

__all__ = [
    "Mock",
    "list_transactions_listed",
    "list_transactions_not_found",
    "list_transactions_provider_rejected",
    "list_transactions_invalid_response",
    "list_transactions_defect",
    "list_transactions_retry",
    "list_transactions_default_answer",
    "get_order_found",
    "get_order_not_found",
    "get_order_provider_rejected",
    "get_order_invalid_response",
    "get_order_defect",
    "get_order_retry",
    "get_order_default_answer",
    "get_payout_batch_found",
    "get_payout_batch_not_found",
    "get_payout_batch_provider_rejected",
    "get_payout_batch_invalid_response",
    "get_payout_batch_defect",
    "get_payout_batch_retry",
    "get_payout_batch_default_answer",
    "get_payout_item_found",
    "get_payout_item_not_found",
    "get_payout_item_provider_rejected",
    "get_payout_item_invalid_response",
    "get_payout_item_defect",
    "get_payout_item_retry",
    "get_payout_item_default_answer",
    "create_payout_batch_created",
    "create_payout_batch_provider_rejected",
    "create_payout_batch_invalid_response",
    "create_payout_batch_defect",
    "create_payout_batch_retry",
    "create_payout_batch_default_answer",
    "cancel_payout_item_canceled",
    "cancel_payout_item_not_found",
    "cancel_payout_item_provider_rejected",
    "cancel_payout_item_invalid_response",
    "cancel_payout_item_defect",
    "cancel_payout_item_retry",
    "cancel_payout_item_default_answer",
]
