# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CAPTURE_TRANSACTION_DEFINITION, CHARGE_PAYMENT_METHOD_DEFINITION, DELETE_CUSTOMER_DEFINITION, DELETE_DISPUTE_EVIDENCE_DEFINITION, DELETE_PAYMENT_METHOD_FROM_VAULT_DEFINITION, GET_CUSTOMER_DEFINITION, GET_DISPUTE_DEFINITION, GET_PAYMENT_METHOD_DEFINITION, GET_REFUND_DEFINITION, GET_TRANSACTION_DEFINITION, REFUND_TRANSACTION_DEFINITION, SEARCH_DISPUTES_DEFINITION, SEARCH_TRANSACTIONS_DEFINITION, UPDATE_CUSTOMER_DEFINITION, VOID_TRANSACTION_DEFINITION
from ..models import CaptureTransactionInput, ChargePaymentMethodInput, CustomerDeleteResult, CustomerProfile, DeleteDisputeEvidenceInput, DisputeEvidenceDeleteResult, DisputeProfile, DisputesPage, GetCustomerInput, GetDisputeInput, GetPaymentMethodInput, GetRefundInput, GetTransactionInput, PaymentMethodDeleteResult, PaymentMethodProfile, RefundProfile, RefundTransactionInput, SearchDisputesInput, SearchTransactionsInput, TransactionProfile, TransactionsPage, UpdateCustomerInput

class Connection:

    __slots__ = ('_get_dispute', '_search_disputes', '_delete_dispute_evidence', '_search_transactions', '_charge_payment_method', '_capture_transaction', '_void_transaction', '_refund_transaction', '_delete_payment_method_from_vault', '_update_customer', '_delete_customer', '_get_customer', '_get_payment_method', '_get_refund', '_get_transaction', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_dispute: Query[GetDisputeInput, DisputeProfile],
        search_disputes: Query[SearchDisputesInput, DisputesPage],
        delete_dispute_evidence: Mutation[DeleteDisputeEvidenceInput, DisputeEvidenceDeleteResult],
        search_transactions: Query[SearchTransactionsInput, TransactionsPage],
        charge_payment_method: Mutation[ChargePaymentMethodInput, TransactionProfile],
        capture_transaction: Mutation[CaptureTransactionInput, TransactionProfile],
        void_transaction: Mutation[GetTransactionInput, TransactionProfile],
        refund_transaction: Mutation[RefundTransactionInput, RefundProfile],
        delete_payment_method_from_vault: Mutation[GetPaymentMethodInput, PaymentMethodDeleteResult],
        update_customer: Mutation[UpdateCustomerInput, CustomerProfile],
        delete_customer: Mutation[GetCustomerInput, CustomerDeleteResult],
        get_customer: Query[GetCustomerInput, CustomerProfile],
        get_payment_method: Query[GetPaymentMethodInput, PaymentMethodProfile],
        get_refund: Query[GetRefundInput, RefundProfile],
        get_transaction: Query[GetTransactionInput, TransactionProfile],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_dispute is None or search_disputes is None or delete_dispute_evidence is None or search_transactions is None or charge_payment_method is None or capture_transaction is None or void_transaction is None or refund_transaction is None or delete_payment_method_from_vault is None or update_customer is None or delete_customer is None or get_customer is None or get_payment_method is None or get_refund is None or get_transaction is None:
            raise ValueError("Braintree connection provider and operations are required")
        if get_dispute.definition().operation != GET_DISPUTE_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if search_disputes.definition().operation != SEARCH_DISPUTES_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if delete_dispute_evidence.definition().operation != DELETE_DISPUTE_EVIDENCE_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if search_transactions.definition().operation != SEARCH_TRANSACTIONS_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if charge_payment_method.definition().operation != CHARGE_PAYMENT_METHOD_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if capture_transaction.definition().operation != CAPTURE_TRANSACTION_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if void_transaction.definition().operation != VOID_TRANSACTION_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if refund_transaction.definition().operation != REFUND_TRANSACTION_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if delete_payment_method_from_vault.definition().operation != DELETE_PAYMENT_METHOD_FROM_VAULT_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if update_customer.definition().operation != UPDATE_CUSTOMER_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if delete_customer.definition().operation != DELETE_CUSTOMER_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if get_customer.definition().operation != GET_CUSTOMER_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if get_payment_method.definition().operation != GET_PAYMENT_METHOD_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if get_refund.definition().operation != GET_REFUND_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        if get_transaction.definition().operation != GET_TRANSACTION_DEFINITION.operation:
            raise ValueError("Braintree connection operation identity differs")
        self.reference = reference
        self._get_dispute = get_dispute
        self._search_disputes = search_disputes
        self._delete_dispute_evidence = delete_dispute_evidence
        self._search_transactions = search_transactions
        self._charge_payment_method = charge_payment_method
        self._capture_transaction = capture_transaction
        self._void_transaction = void_transaction
        self._refund_transaction = refund_transaction
        self._delete_payment_method_from_vault = delete_payment_method_from_vault
        self._update_customer = update_customer
        self._delete_customer = delete_customer
        self._get_customer = get_customer
        self._get_payment_method = get_payment_method
        self._get_refund = get_refund
        self._get_transaction = get_transaction
        self._client = client

    def get_dispute(self) -> Query[GetDisputeInput, DisputeProfile]:
        return self._get_dispute

    def search_disputes(self) -> Query[SearchDisputesInput, DisputesPage]:
        return self._search_disputes

    def delete_dispute_evidence(self) -> Mutation[DeleteDisputeEvidenceInput, DisputeEvidenceDeleteResult]:
        return self._delete_dispute_evidence

    def search_transactions(self) -> Query[SearchTransactionsInput, TransactionsPage]:
        return self._search_transactions

    def charge_payment_method(self) -> Mutation[ChargePaymentMethodInput, TransactionProfile]:
        return self._charge_payment_method

    def capture_transaction(self) -> Mutation[CaptureTransactionInput, TransactionProfile]:
        return self._capture_transaction

    def void_transaction(self) -> Mutation[GetTransactionInput, TransactionProfile]:
        return self._void_transaction

    def refund_transaction(self) -> Mutation[RefundTransactionInput, RefundProfile]:
        return self._refund_transaction

    def delete_payment_method_from_vault(self) -> Mutation[GetPaymentMethodInput, PaymentMethodDeleteResult]:
        return self._delete_payment_method_from_vault

    def update_customer(self) -> Mutation[UpdateCustomerInput, CustomerProfile]:
        return self._update_customer

    def delete_customer(self) -> Mutation[GetCustomerInput, CustomerDeleteResult]:
        return self._delete_customer

    def get_customer(self) -> Query[GetCustomerInput, CustomerProfile]:
        return self._get_customer

    def get_payment_method(self) -> Query[GetPaymentMethodInput, PaymentMethodProfile]:
        return self._get_payment_method

    def get_refund(self) -> Query[GetRefundInput, RefundProfile]:
        return self._get_refund

    def get_transaction(self) -> Query[GetTransactionInput, TransactionProfile]:
        return self._get_transaction

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "braintree.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Braintree connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.braintree.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Braintree client is required")
    return Connection(reference, client.get_dispute(), client.search_disputes(), client.delete_dispute_evidence(), client.search_transactions(), client.charge_payment_method(), client.capture_transaction(), client.void_transaction(), client.refund_transaction(), client.delete_payment_method_from_vault(), client.update_customer(), client.delete_customer(), client.get_customer(), client.get_payment_method(), client.get_refund(), client.get_transaction(), client)

setattr(new_connection, '__module__', 'dex_connectors.braintree.connection')


def new_connection_with_operations(
    get_dispute: Query[GetDisputeInput, DisputeProfile],
    search_disputes: Query[SearchDisputesInput, DisputesPage],
    delete_dispute_evidence: Mutation[DeleteDisputeEvidenceInput, DisputeEvidenceDeleteResult],
    search_transactions: Query[SearchTransactionsInput, TransactionsPage],
    charge_payment_method: Mutation[ChargePaymentMethodInput, TransactionProfile],
    capture_transaction: Mutation[CaptureTransactionInput, TransactionProfile],
    void_transaction: Mutation[GetTransactionInput, TransactionProfile],
    refund_transaction: Mutation[RefundTransactionInput, RefundProfile],
    delete_payment_method_from_vault: Mutation[GetPaymentMethodInput, PaymentMethodDeleteResult],
    update_customer: Mutation[UpdateCustomerInput, CustomerProfile],
    delete_customer: Mutation[GetCustomerInput, CustomerDeleteResult],
    get_customer: Query[GetCustomerInput, CustomerProfile],
    get_payment_method: Query[GetPaymentMethodInput, PaymentMethodProfile],
    get_refund: Query[GetRefundInput, RefundProfile],
    get_transaction: Query[GetTransactionInput, TransactionProfile],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_dispute, search_disputes, delete_dispute_evidence, search_transactions, charge_payment_method, capture_transaction, void_transaction, refund_transaction, delete_payment_method_from_vault, update_customer, delete_customer, get_customer, get_payment_method, get_refund, get_transaction)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.braintree.connection')


class CredentialMaterialError(ValueError):
    "Stored Braintree credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Braintree stored credential does not match the connector credential fields")
        if set(material) - set(('publicKey', 'privateKey')):
            raise CredentialMaterialError("Braintree stored credential does not match the connector credential fields")
        public_key = material.get("publicKey")
        if public_key is not None and not (isinstance(public_key, str)):
            raise CredentialMaterialError("Braintree credential publicKey has an invalid type")
        private_key = material.get("privateKey")
        if private_key is not None and not (isinstance(private_key, str)):
            raise CredentialMaterialError("Braintree credential privateKey has an invalid type")
        if not public_key:
            raise CredentialMaterialError("Braintree credential publicKey is required")
        if not private_key:
            raise CredentialMaterialError("Braintree credential privateKey is required")
        return Credentials(public_key, SecretString(private_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Braintree connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Braintree project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Braintree project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.braintree.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "apiVersion", "timeout", "maxResponseBytes", "evidenceDirectory"}:
        raise ValueError("Braintree configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Braintree configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "apiVersion" in value:
        api_version = value["apiVersion"]
        if not (isinstance(api_version, str)):
            raise ValueError("Braintree configuration apiVersion has an invalid type")
        config_arguments['api_version'] = api_version
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Braintree configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Braintree configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    if "evidenceDirectory" in value:
        evidence_directory = value["evidenceDirectory"]
        if not (isinstance(evidence_directory, str)):
            raise ValueError("Braintree configuration evidenceDirectory has an invalid type")
        config_arguments['evidence_directory'] = evidence_directory
    return Config(**config_arguments)
