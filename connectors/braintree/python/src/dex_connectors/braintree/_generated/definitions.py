# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "braintree"
PROVIDER = "braintree"
GET_DISPUTE_OPERATION_ID = "getDispute"
SEARCH_DISPUTES_OPERATION_ID = "searchDisputes"
ACCEPT_DISPUTE_OPERATION_ID = "acceptDispute"
CREATE_DISPUTE_TEXT_EVIDENCE_OPERATION_ID = "createDisputeTextEvidence"
CREATE_DISPUTE_FILE_EVIDENCE_OPERATION_ID = "createDisputeFileEvidence"
DELETE_DISPUTE_EVIDENCE_OPERATION_ID = "deleteDisputeEvidence"
FINALIZE_DISPUTE_OPERATION_ID = "finalizeDispute"
SEARCH_TRANSACTIONS_OPERATION_ID = "searchTransactions"
CHARGE_PAYMENT_METHOD_OPERATION_ID = "chargePaymentMethod"
CAPTURE_TRANSACTION_OPERATION_ID = "captureTransaction"
VOID_TRANSACTION_OPERATION_ID = "voidTransaction"
REFUND_TRANSACTION_OPERATION_ID = "refundTransaction"
VAULT_PAYMENT_METHOD_OPERATION_ID = "vaultPaymentMethod"
UPDATE_CREDIT_CARD_CARDHOLDER_NAME_OPERATION_ID = "updateCreditCardCardholderName"
UPDATE_CREDIT_CARD_EXPIRATION_DATE_OPERATION_ID = "updateCreditCardExpirationDate"
UPDATE_CREDIT_CARD_BILLING_ADDRESS_OPERATION_ID = "updateCreditCardBillingAddress"
DELETE_PAYMENT_METHOD_FROM_VAULT_OPERATION_ID = "deletePaymentMethodFromVault"
CREATE_CUSTOMER_OPERATION_ID = "createCustomer"
UPDATE_CUSTOMER_OPERATION_ID = "updateCustomer"
DELETE_CUSTOMER_OPERATION_ID = "deleteCustomer"
GET_CUSTOMER_OPERATION_ID = "getCustomer"
GET_PAYMENT_METHOD_OPERATION_ID = "getPaymentMethod"
GET_REFUND_OPERATION_ID = "getRefund"
GET_TRANSACTION_OPERATION_ID = "getTransaction"
ACCEPTED = "accepted"
CAPTURED = "captured"
CHARGED = "charged"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FINALIZED = "finalized"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
REFUNDED = "refunded"
SEARCHED = "searched"
UNCERTAIN = "uncertain"
UPDATED = "updated"
VAULTED = "vaulted"
VOIDED = "voided"

GET_DISPUTE_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DISPUTE_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The dispute or evidence was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned invalid dispute JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

SEARCH_DISPUTES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_DISPUTES_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The dispute or evidence was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned invalid dispute JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

ACCEPT_DISPUTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, ACCEPT_DISPUTE_OPERATION_ID),
    (
        BranchDefinition(ACCEPTED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The dispute or evidence was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The outcome cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_DISPUTE_TEXT_EVIDENCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DISPUTE_TEXT_EVIDENCE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The dispute or evidence was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The outcome cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

CREATE_DISPUTE_FILE_EVIDENCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DISPUTE_FILE_EVIDENCE_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Braintree returned the created evidence.", False),
        BranchDefinition(NOT_FOUND, "The dispute was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the file.", True),
        BranchDefinition(DEFECT, "Invalid file or input or credentials.", True),
        BranchDefinition(UNCERTAIN, "The outcome cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DELETE_DISPUTE_EVIDENCE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_DISPUTE_EVIDENCE_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The dispute or evidence was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned invalid dispute JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

FINALIZE_DISPUTE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, FINALIZE_DISPUTE_OPERATION_ID),
    (
        BranchDefinition(FINALIZED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The dispute or evidence was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The outcome cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

SEARCH_TRANSACTIONS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, SEARCH_TRANSACTIONS_OPERATION_ID),
    (
        BranchDefinition(SEARCHED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The selected resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned invalid search JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CHARGE_PAYMENT_METHOD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CHARGE_PAYMENT_METHOD_OPERATION_ID),
    (
        BranchDefinition(CHARGED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The selected resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CAPTURE_TRANSACTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CAPTURE_TRANSACTION_OPERATION_ID),
    (
        BranchDefinition(CAPTURED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The selected resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

VOID_TRANSACTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, VOID_TRANSACTION_OPERATION_ID),
    (
        BranchDefinition(VOIDED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The selected resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

REFUND_TRANSACTION_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, REFUND_TRANSACTION_OPERATION_ID),
    (
        BranchDefinition(REFUNDED, "Braintree returned the requested result.", False),
        BranchDefinition(NOT_FOUND, "The selected resource was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the request.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

VAULT_PAYMENT_METHOD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, VAULT_PAYMENT_METHOD_OPERATION_ID),
    (
        BranchDefinition(VAULTED, "A vaulted payment method was returned.", False),
        BranchDefinition(NOT_FOUND, "The selected payment method was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the mutation.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The outcome cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CREDIT_CARD_CARDHOLDER_NAME_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CREDIT_CARD_CARDHOLDER_NAME_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The cardholder name was updated.", False),
        BranchDefinition(NOT_FOUND, "The selected payment method was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the mutation.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The outcome cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CREDIT_CARD_EXPIRATION_DATE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CREDIT_CARD_EXPIRATION_DATE_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The expiration date was updated.", False),
        BranchDefinition(NOT_FOUND, "The selected payment method was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the mutation.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The outcome cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CREDIT_CARD_BILLING_ADDRESS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CREDIT_CARD_BILLING_ADDRESS_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "The billing address was updated.", False),
        BranchDefinition(NOT_FOUND, "The selected payment method was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the mutation.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The outcome cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

DELETE_PAYMENT_METHOD_FROM_VAULT_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_PAYMENT_METHOD_FROM_VAULT_OPERATION_ID),
    (
        BranchDefinition(DELETED, "The vaulted payment method was deleted.", False),
        BranchDefinition(NOT_FOUND, "The payment method was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed deletion JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

CREATE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Braintree created the customer.", False),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected creation.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
        BranchDefinition(UNCERTAIN, "The customer outcome cannot be confirmed after the send cap.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

UPDATE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Braintree updated the customer.", False),
        BranchDefinition(NOT_FOUND, "The customer was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed customer JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_CUSTOMER_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Braintree deleted the customer.", False),
        BranchDefinition(NOT_FOUND, "The customer was not found.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree rejected deletion because payment methods may remain.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed deletion JSON.", True),
        BranchDefinition(DEFECT, "Input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

GET_CUSTOMER_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_CUSTOMER_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Braintree returned the customer.", False),
        BranchDefinition(NOT_FOUND, "The node is absent or has another type.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_PAYMENT_METHOD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_PAYMENT_METHOD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Braintree returned the payment method.", False),
        BranchDefinition(NOT_FOUND, "The node is absent or has another type.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_REFUND_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_REFUND_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Braintree returned the refund.", False),
        BranchDefinition(NOT_FOUND, "The node is absent or has another type.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree definitively rejected the query.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_TRANSACTION_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_TRANSACTION_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Braintree returned the transaction.", False),
        BranchDefinition(NOT_FOUND, "The node is absent or is another object type.", True),
        BranchDefinition(PROVIDER_REJECTED, "Braintree returned a definite GraphQL or HTTP rejection.", True),
        BranchDefinition(INVALID_RESPONSE, "Braintree returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)
