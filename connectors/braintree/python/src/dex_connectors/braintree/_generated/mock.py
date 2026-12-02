# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CaptureTransactionInput, ChargePaymentMethodInput, CustomerDeleteResult, CustomerProfile, DeleteDisputeEvidenceInput, DisputeEvidenceDeleteResult, DisputeEvidenceProfile, DisputeProfile, DisputesPage, GetCustomerInput, GetDisputeInput, GetPaymentMethodInput, GetRefundInput, GetTransactionInput, PaymentMethodDeleteResult, PaymentMethodProfile, RefundProfile, RefundTransactionInput, SearchDisputesInput, SearchTransactionsInput, TransactionProfile, TransactionsPage, UpdateCustomerInput
from .definitions import CONNECTOR_ID, CAPTURED, CAPTURE_TRANSACTION_DEFINITION, CHARGED, CHARGE_PAYMENT_METHOD_DEFINITION, DEFECT, DELETED, DELETE_CUSTOMER_DEFINITION, DELETE_DISPUTE_EVIDENCE_DEFINITION, DELETE_PAYMENT_METHOD_FROM_VAULT_DEFINITION, FOUND, GET_CUSTOMER_DEFINITION, GET_DISPUTE_DEFINITION, GET_PAYMENT_METHOD_DEFINITION, GET_REFUND_DEFINITION, GET_TRANSACTION_DEFINITION, INVALID_RESPONSE, NOT_FOUND, PROVIDER_REJECTED, REFUNDED, REFUND_TRANSACTION_DEFINITION, SEARCHED, SEARCH_DISPUTES_DEFINITION, SEARCH_TRANSACTIONS_DEFINITION, UPDATED, UPDATE_CUSTOMER_DEFINITION, VOIDED, VOID_TRANSACTION_DEFINITION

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

def delete_dispute_evidence_deleted(value: DisputeEvidenceDeleteResult, failure: Failure | None = None) -> Case[DisputeEvidenceDeleteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_dispute_evidence_deleted, '__module__', "dex_connectors.braintree.braintreemock")

def delete_dispute_evidence_not_found(value: DisputeEvidenceDeleteResult, failure: Failure | None = None) -> Case[DisputeEvidenceDeleteResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_dispute_evidence_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def delete_dispute_evidence_provider_rejected(value: DisputeEvidenceDeleteResult, failure: Failure | None = None) -> Case[DisputeEvidenceDeleteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_dispute_evidence_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def delete_dispute_evidence_invalid_response(value: DisputeEvidenceDeleteResult, failure: Failure | None = None) -> Case[DisputeEvidenceDeleteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_dispute_evidence_invalid_response, '__module__', "dex_connectors.braintree.braintreemock")

def delete_dispute_evidence_defect(value: DisputeEvidenceDeleteResult, failure: Failure | None = None) -> Case[DisputeEvidenceDeleteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_dispute_evidence_defect, '__module__', "dex_connectors.braintree.braintreemock")

def delete_dispute_evidence_retry(failure: Failure, after_seconds: float = 0) -> Case[DisputeEvidenceDeleteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_dispute_evidence_retry, '__module__', "dex_connectors.braintree.braintreemock")

def delete_dispute_evidence_deleted_default() -> Case[DisputeEvidenceDeleteResult]:
    return Case.branch_result(DELETED, DisputeEvidenceDeleteResult(dispute_id='dispute-1', evidence_id='evidence-1', deleted=True))

setattr(delete_dispute_evidence_deleted_default, '__module__', "dex_connectors.braintree.braintreemock")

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

def charge_payment_method_charged(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(CHARGED, value, failure)

setattr(charge_payment_method_charged, '__module__', "dex_connectors.braintree.braintreemock")

def charge_payment_method_not_found(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(charge_payment_method_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def charge_payment_method_provider_rejected(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(charge_payment_method_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def charge_payment_method_defect(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(charge_payment_method_defect, '__module__', "dex_connectors.braintree.braintreemock")

def charge_payment_method_retry(failure: Failure, after_seconds: float = 0) -> Case[TransactionProfile]:
    return Case.retry(failure, after_seconds)

setattr(charge_payment_method_retry, '__module__', "dex_connectors.braintree.braintreemock")

def charge_payment_method_charged_default() -> Case[TransactionProfile]:
    return Case.branch_result(CHARGED, TransactionProfile(id='txn-1', status='SUBMITTED_FOR_SETTLEMENT'))

setattr(charge_payment_method_charged_default, '__module__', "dex_connectors.braintree.braintreemock")

def capture_transaction_captured(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(CAPTURED, value, failure)

setattr(capture_transaction_captured, '__module__', "dex_connectors.braintree.braintreemock")

def capture_transaction_not_found(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(capture_transaction_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def capture_transaction_provider_rejected(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(capture_transaction_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def capture_transaction_defect(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(capture_transaction_defect, '__module__', "dex_connectors.braintree.braintreemock")

def capture_transaction_retry(failure: Failure, after_seconds: float = 0) -> Case[TransactionProfile]:
    return Case.retry(failure, after_seconds)

setattr(capture_transaction_retry, '__module__', "dex_connectors.braintree.braintreemock")

def capture_transaction_captured_default() -> Case[TransactionProfile]:
    return Case.branch_result(CAPTURED, TransactionProfile(id='txn-1', status='SUBMITTED_FOR_SETTLEMENT'))

setattr(capture_transaction_captured_default, '__module__', "dex_connectors.braintree.braintreemock")

def void_transaction_voided(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(VOIDED, value, failure)

setattr(void_transaction_voided, '__module__', "dex_connectors.braintree.braintreemock")

def void_transaction_not_found(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(void_transaction_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def void_transaction_provider_rejected(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(void_transaction_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def void_transaction_defect(value: TransactionProfile, failure: Failure | None = None) -> Case[TransactionProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(void_transaction_defect, '__module__', "dex_connectors.braintree.braintreemock")

def void_transaction_retry(failure: Failure, after_seconds: float = 0) -> Case[TransactionProfile]:
    return Case.retry(failure, after_seconds)

setattr(void_transaction_retry, '__module__', "dex_connectors.braintree.braintreemock")

def void_transaction_voided_default() -> Case[TransactionProfile]:
    return Case.branch_result(VOIDED, TransactionProfile(id='txn-1', status='SUBMITTED_FOR_SETTLEMENT'))

setattr(void_transaction_voided_default, '__module__', "dex_connectors.braintree.braintreemock")

def refund_transaction_refunded(value: RefundProfile, failure: Failure | None = None) -> Case[RefundProfile]:
    return Case.branch_result(REFUNDED, value, failure)

setattr(refund_transaction_refunded, '__module__', "dex_connectors.braintree.braintreemock")

def refund_transaction_not_found(value: RefundProfile, failure: Failure | None = None) -> Case[RefundProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(refund_transaction_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def refund_transaction_provider_rejected(value: RefundProfile, failure: Failure | None = None) -> Case[RefundProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(refund_transaction_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def refund_transaction_defect(value: RefundProfile, failure: Failure | None = None) -> Case[RefundProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(refund_transaction_defect, '__module__', "dex_connectors.braintree.braintreemock")

def refund_transaction_retry(failure: Failure, after_seconds: float = 0) -> Case[RefundProfile]:
    return Case.retry(failure, after_seconds)

setattr(refund_transaction_retry, '__module__', "dex_connectors.braintree.braintreemock")

def refund_transaction_refunded_default() -> Case[RefundProfile]:
    return Case.branch_result(REFUNDED, RefundProfile(id='refund-1', status='SETTLED'))

setattr(refund_transaction_refunded_default, '__module__', "dex_connectors.braintree.braintreemock")

def delete_payment_method_from_vault_deleted(value: PaymentMethodDeleteResult, failure: Failure | None = None) -> Case[PaymentMethodDeleteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_payment_method_from_vault_deleted, '__module__', "dex_connectors.braintree.braintreemock")

def delete_payment_method_from_vault_not_found(value: PaymentMethodDeleteResult, failure: Failure | None = None) -> Case[PaymentMethodDeleteResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_payment_method_from_vault_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def delete_payment_method_from_vault_provider_rejected(value: PaymentMethodDeleteResult, failure: Failure | None = None) -> Case[PaymentMethodDeleteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_payment_method_from_vault_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def delete_payment_method_from_vault_invalid_response(value: PaymentMethodDeleteResult, failure: Failure | None = None) -> Case[PaymentMethodDeleteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_payment_method_from_vault_invalid_response, '__module__', "dex_connectors.braintree.braintreemock")

def delete_payment_method_from_vault_defect(value: PaymentMethodDeleteResult, failure: Failure | None = None) -> Case[PaymentMethodDeleteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_payment_method_from_vault_defect, '__module__', "dex_connectors.braintree.braintreemock")

def delete_payment_method_from_vault_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentMethodDeleteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_payment_method_from_vault_retry, '__module__', "dex_connectors.braintree.braintreemock")

def delete_payment_method_from_vault_deleted_default() -> Case[PaymentMethodDeleteResult]:
    return Case.branch_result(DELETED, PaymentMethodDeleteResult(payment_method_id='payment-method-1', deleted=True))

setattr(delete_payment_method_from_vault_deleted_default, '__module__', "dex_connectors.braintree.braintreemock")

def update_customer_updated(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_customer_updated, '__module__', "dex_connectors.braintree.braintreemock")

def update_customer_not_found(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_customer_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def update_customer_provider_rejected(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_customer_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def update_customer_invalid_response(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_customer_invalid_response, '__module__', "dex_connectors.braintree.braintreemock")

def update_customer_defect(value: CustomerProfile, failure: Failure | None = None) -> Case[CustomerProfile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_customer_defect, '__module__', "dex_connectors.braintree.braintreemock")

def update_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerProfile]:
    return Case.retry(failure, after_seconds)

setattr(update_customer_retry, '__module__', "dex_connectors.braintree.braintreemock")

def update_customer_updated_default() -> Case[CustomerProfile]:
    return Case.branch_result(UPDATED, CustomerProfile(id='customer-1', first_name='Ada', last_name='Lovelace', email='ada@example.com'))

setattr(update_customer_updated_default, '__module__', "dex_connectors.braintree.braintreemock")

def delete_customer_deleted(value: CustomerDeleteResult, failure: Failure | None = None) -> Case[CustomerDeleteResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_customer_deleted, '__module__', "dex_connectors.braintree.braintreemock")

def delete_customer_not_found(value: CustomerDeleteResult, failure: Failure | None = None) -> Case[CustomerDeleteResult]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_customer_not_found, '__module__', "dex_connectors.braintree.braintreemock")

def delete_customer_provider_rejected(value: CustomerDeleteResult, failure: Failure | None = None) -> Case[CustomerDeleteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_customer_provider_rejected, '__module__', "dex_connectors.braintree.braintreemock")

def delete_customer_invalid_response(value: CustomerDeleteResult, failure: Failure | None = None) -> Case[CustomerDeleteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_customer_invalid_response, '__module__', "dex_connectors.braintree.braintreemock")

def delete_customer_defect(value: CustomerDeleteResult, failure: Failure | None = None) -> Case[CustomerDeleteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_customer_defect, '__module__', "dex_connectors.braintree.braintreemock")

def delete_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerDeleteResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_customer_retry, '__module__', "dex_connectors.braintree.braintreemock")

def delete_customer_deleted_default() -> Case[CustomerDeleteResult]:
    return Case.branch_result(DELETED, CustomerDeleteResult(customer_id='customer-1', deleted=True))

setattr(delete_customer_deleted_default, '__module__', "dex_connectors.braintree.braintreemock")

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
        self.delete_dispute_evidence_script: Mutation[DeleteDisputeEvidenceInput, DisputeEvidenceDeleteResult] = Mutation(DELETE_DISPUTE_EVIDENCE_DEFINITION)
        self.delete_dispute_evidence_script.default(delete_dispute_evidence_deleted_default())
        self.search_transactions_script: Query[SearchTransactionsInput, TransactionsPage] = Query(SEARCH_TRANSACTIONS_DEFINITION)
        self.search_transactions_script.default(search_transactions_searched_default())
        self.charge_payment_method_script: Mutation[ChargePaymentMethodInput, TransactionProfile] = Mutation(CHARGE_PAYMENT_METHOD_DEFINITION)
        self.charge_payment_method_script.default(charge_payment_method_charged_default())
        self.capture_transaction_script: Mutation[CaptureTransactionInput, TransactionProfile] = Mutation(CAPTURE_TRANSACTION_DEFINITION)
        self.capture_transaction_script.default(capture_transaction_captured_default())
        self.void_transaction_script: Mutation[GetTransactionInput, TransactionProfile] = Mutation(VOID_TRANSACTION_DEFINITION)
        self.void_transaction_script.default(void_transaction_voided_default())
        self.refund_transaction_script: Mutation[RefundTransactionInput, RefundProfile] = Mutation(REFUND_TRANSACTION_DEFINITION)
        self.refund_transaction_script.default(refund_transaction_refunded_default())
        self.delete_payment_method_from_vault_script: Mutation[GetPaymentMethodInput, PaymentMethodDeleteResult] = Mutation(DELETE_PAYMENT_METHOD_FROM_VAULT_DEFINITION)
        self.delete_payment_method_from_vault_script.default(delete_payment_method_from_vault_deleted_default())
        self.update_customer_script: Mutation[UpdateCustomerInput, CustomerProfile] = Mutation(UPDATE_CUSTOMER_DEFINITION)
        self.update_customer_script.default(update_customer_updated_default())
        self.delete_customer_script: Mutation[GetCustomerInput, CustomerDeleteResult] = Mutation(DELETE_CUSTOMER_DEFINITION)
        self.delete_customer_script.default(delete_customer_deleted_default())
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
            delete_dispute_evidence=self.delete_dispute_evidence_script,
            search_transactions=self.search_transactions_script,
            charge_payment_method=self.charge_payment_method_script,
            capture_transaction=self.capture_transaction_script,
            void_transaction=self.void_transaction_script,
            refund_transaction=self.refund_transaction_script,
            delete_payment_method_from_vault=self.delete_payment_method_from_vault_script,
            update_customer=self.update_customer_script,
            delete_customer=self.delete_customer_script,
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
    "delete_dispute_evidence_deleted",
    "delete_dispute_evidence_not_found",
    "delete_dispute_evidence_provider_rejected",
    "delete_dispute_evidence_invalid_response",
    "delete_dispute_evidence_defect",
    "delete_dispute_evidence_retry",
    "delete_dispute_evidence_deleted_default",
    "search_transactions_searched",
    "search_transactions_not_found",
    "search_transactions_provider_rejected",
    "search_transactions_invalid_response",
    "search_transactions_defect",
    "search_transactions_retry",
    "search_transactions_searched_default",
    "charge_payment_method_charged",
    "charge_payment_method_not_found",
    "charge_payment_method_provider_rejected",
    "charge_payment_method_defect",
    "charge_payment_method_retry",
    "charge_payment_method_charged_default",
    "capture_transaction_captured",
    "capture_transaction_not_found",
    "capture_transaction_provider_rejected",
    "capture_transaction_defect",
    "capture_transaction_retry",
    "capture_transaction_captured_default",
    "void_transaction_voided",
    "void_transaction_not_found",
    "void_transaction_provider_rejected",
    "void_transaction_defect",
    "void_transaction_retry",
    "void_transaction_voided_default",
    "refund_transaction_refunded",
    "refund_transaction_not_found",
    "refund_transaction_provider_rejected",
    "refund_transaction_defect",
    "refund_transaction_retry",
    "refund_transaction_refunded_default",
    "delete_payment_method_from_vault_deleted",
    "delete_payment_method_from_vault_not_found",
    "delete_payment_method_from_vault_provider_rejected",
    "delete_payment_method_from_vault_invalid_response",
    "delete_payment_method_from_vault_defect",
    "delete_payment_method_from_vault_retry",
    "delete_payment_method_from_vault_deleted_default",
    "update_customer_updated",
    "update_customer_not_found",
    "update_customer_provider_rejected",
    "update_customer_invalid_response",
    "update_customer_defect",
    "update_customer_retry",
    "update_customer_updated_default",
    "delete_customer_deleted",
    "delete_customer_not_found",
    "delete_customer_provider_rejected",
    "delete_customer_invalid_response",
    "delete_customer_defect",
    "delete_customer_retry",
    "delete_customer_deleted_default",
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
