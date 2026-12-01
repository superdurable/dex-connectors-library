# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CANCEL_PAYOUT_ITEM_DEFINITION, CREATE_PAYOUT_BATCH_DEFINITION, GET_ORDER_DEFINITION, GET_PAYOUT_BATCH_DEFINITION, GET_PAYOUT_ITEM_DEFINITION, LIST_TRANSACTIONS_DEFINITION
from ..models import CancelPayoutItemInput, CreatePayoutBatchInput, GetOrderInput, GetPayoutBatchInput, GetPayoutItemInput, ListTransactionsInput, Order, PayoutBatch, PayoutItem, TransactionPage

class Connection:

    __slots__ = ('_list_transactions', '_get_order', '_get_payout_batch', '_get_payout_item', '_create_payout_batch', '_cancel_payout_item', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_transactions: Query[ListTransactionsInput, TransactionPage],
        get_order: Query[GetOrderInput, Order],
        get_payout_batch: Query[GetPayoutBatchInput, PayoutBatch],
        get_payout_item: Query[GetPayoutItemInput, PayoutItem],
        create_payout_batch: Mutation[CreatePayoutBatchInput, PayoutBatch],
        cancel_payout_item: Mutation[CancelPayoutItemInput, PayoutItem],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_transactions is None or get_order is None or get_payout_batch is None or get_payout_item is None or create_payout_batch is None or cancel_payout_item is None:
            raise ValueError("PayPal connection provider and operations are required")
        if list_transactions.definition().operation != LIST_TRANSACTIONS_DEFINITION.operation:
            raise ValueError("PayPal connection operation identity differs")
        if get_order.definition().operation != GET_ORDER_DEFINITION.operation:
            raise ValueError("PayPal connection operation identity differs")
        if get_payout_batch.definition().operation != GET_PAYOUT_BATCH_DEFINITION.operation:
            raise ValueError("PayPal connection operation identity differs")
        if get_payout_item.definition().operation != GET_PAYOUT_ITEM_DEFINITION.operation:
            raise ValueError("PayPal connection operation identity differs")
        if create_payout_batch.definition().operation != CREATE_PAYOUT_BATCH_DEFINITION.operation:
            raise ValueError("PayPal connection operation identity differs")
        if cancel_payout_item.definition().operation != CANCEL_PAYOUT_ITEM_DEFINITION.operation:
            raise ValueError("PayPal connection operation identity differs")
        self.reference = reference
        self._list_transactions = list_transactions
        self._get_order = get_order
        self._get_payout_batch = get_payout_batch
        self._get_payout_item = get_payout_item
        self._create_payout_batch = create_payout_batch
        self._cancel_payout_item = cancel_payout_item
        self._client = client

    def list_transactions(self) -> Query[ListTransactionsInput, TransactionPage]:
        return self._list_transactions

    def get_order(self) -> Query[GetOrderInput, Order]:
        return self._get_order

    def get_payout_batch(self) -> Query[GetPayoutBatchInput, PayoutBatch]:
        return self._get_payout_batch

    def get_payout_item(self) -> Query[GetPayoutItemInput, PayoutItem]:
        return self._get_payout_item

    def create_payout_batch(self) -> Mutation[CreatePayoutBatchInput, PayoutBatch]:
        return self._create_payout_batch

    def cancel_payout_item(self) -> Mutation[CancelPayoutItemInput, PayoutItem]:
        return self._cancel_payout_item

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "paypal.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("PayPal connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.paypal.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("PayPal client is required")
    return Connection(reference, client.list_transactions(), client.get_order(), client.get_payout_batch(), client.get_payout_item(), client.create_payout_batch(), client.cancel_payout_item(), client)

setattr(new_connection, '__module__', 'dex_connectors.paypal.connection')


def new_connection_with_operations(
    list_transactions: Query[ListTransactionsInput, TransactionPage],
    get_order: Query[GetOrderInput, Order],
    get_payout_batch: Query[GetPayoutBatchInput, PayoutBatch],
    get_payout_item: Query[GetPayoutItemInput, PayoutItem],
    create_payout_batch: Mutation[CreatePayoutBatchInput, PayoutBatch],
    cancel_payout_item: Mutation[CancelPayoutItemInput, PayoutItem],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_transactions, get_order, get_payout_batch, get_payout_item, create_payout_batch, cancel_payout_item)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.paypal.connection')


class CredentialMaterialError(ValueError):
    "Stored PayPal credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("PayPal stored credential does not match the connector credential fields")
        if set(material) - set(('client_id', 'client_secret')):
            raise CredentialMaterialError("PayPal stored credential does not match the connector credential fields")
        client_id = material.get("client_id")
        if client_id is not None and not (isinstance(client_id, str)):
            raise CredentialMaterialError("PayPal credential client_id has an invalid type")
        client_secret = material.get("client_secret")
        if client_secret is not None and not (isinstance(client_secret, str)):
            raise CredentialMaterialError("PayPal credential client_secret has an invalid type")
        if not client_id:
            raise CredentialMaterialError("PayPal credential client_id is required")
        if not client_secret:
            raise CredentialMaterialError("PayPal credential client_secret is required")
        return Credentials(client_id, SecretString(client_secret))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("PayPal connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("PayPal project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("PayPal project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.paypal.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("PayPal configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("PayPal configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("PayPal configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("PayPal configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
