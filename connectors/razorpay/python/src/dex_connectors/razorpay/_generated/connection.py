# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CANCEL_PAYMENT_LINK_DEFINITION, CAPTURE_PAYMENT_DEFINITION, CREATE_NORMAL_REFUND_DEFINITION, CREATE_ORDER_DEFINITION, CREATE_PAYMENT_LINK_DEFINITION, GET_ORDER_DEFINITION, GET_PAYMENT_DEFINITION, GET_PAYMENT_LINK_DEFINITION, GET_REFUND_DEFINITION, LIST_ORDERS_DEFINITION, LIST_PAYMENTS_DEFINITION, LIST_PAYMENT_LINKS_DEFINITION, LIST_REFUNDS_DEFINITION
from ..models import CancelPaymentLinkInput, CapturePaymentInput, CreateNormalRefundInput, CreateOrderInput, CreatePaymentLinkInput, GetOrderInput, GetPaymentInput, GetPaymentLinkInput, GetRefundInput, ListOrdersInput, ListPaymentLinksInput, ListPaymentsInput, ListRefundsInput, OrderPage, OrderSummary, PaymentLinkPage, PaymentLinkSummary, PaymentPage, PaymentStatus, RefundPage, RefundStatus

class Connection:

    __slots__ = ('_get_payment', '_list_payment_links', '_get_payment_link', '_create_payment_link', '_cancel_payment_link', '_list_refunds', '_get_refund', '_create_normal_refund', '_list_payments', '_capture_payment', '_list_orders', '_get_order', '_create_order', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_payment: Query[GetPaymentInput, PaymentStatus],
        list_payment_links: Query[ListPaymentLinksInput, PaymentLinkPage],
        get_payment_link: Query[GetPaymentLinkInput, PaymentLinkSummary],
        create_payment_link: Mutation[CreatePaymentLinkInput, PaymentLinkSummary],
        cancel_payment_link: Mutation[CancelPaymentLinkInput, PaymentLinkSummary],
        list_refunds: Query[ListRefundsInput, RefundPage],
        get_refund: Query[GetRefundInput, RefundStatus],
        create_normal_refund: Mutation[CreateNormalRefundInput, RefundStatus],
        list_payments: Query[ListPaymentsInput, PaymentPage],
        capture_payment: Mutation[CapturePaymentInput, PaymentStatus],
        list_orders: Query[ListOrdersInput, OrderPage],
        get_order: Query[GetOrderInput, OrderSummary],
        create_order: Mutation[CreateOrderInput, OrderSummary],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_payment is None or list_payment_links is None or get_payment_link is None or create_payment_link is None or cancel_payment_link is None or list_refunds is None or get_refund is None or create_normal_refund is None or list_payments is None or capture_payment is None or list_orders is None or get_order is None or create_order is None:
            raise ValueError("Razorpay connection provider and operations are required")
        if get_payment.definition().operation != GET_PAYMENT_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if list_payment_links.definition().operation != LIST_PAYMENT_LINKS_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if get_payment_link.definition().operation != GET_PAYMENT_LINK_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if create_payment_link.definition().operation != CREATE_PAYMENT_LINK_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if cancel_payment_link.definition().operation != CANCEL_PAYMENT_LINK_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if list_refunds.definition().operation != LIST_REFUNDS_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if get_refund.definition().operation != GET_REFUND_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if create_normal_refund.definition().operation != CREATE_NORMAL_REFUND_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if list_payments.definition().operation != LIST_PAYMENTS_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if capture_payment.definition().operation != CAPTURE_PAYMENT_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if list_orders.definition().operation != LIST_ORDERS_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if get_order.definition().operation != GET_ORDER_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        if create_order.definition().operation != CREATE_ORDER_DEFINITION.operation:
            raise ValueError("Razorpay connection operation identity differs")
        self.reference = reference
        self._get_payment = get_payment
        self._list_payment_links = list_payment_links
        self._get_payment_link = get_payment_link
        self._create_payment_link = create_payment_link
        self._cancel_payment_link = cancel_payment_link
        self._list_refunds = list_refunds
        self._get_refund = get_refund
        self._create_normal_refund = create_normal_refund
        self._list_payments = list_payments
        self._capture_payment = capture_payment
        self._list_orders = list_orders
        self._get_order = get_order
        self._create_order = create_order
        self._client = client

    def get_payment(self) -> Query[GetPaymentInput, PaymentStatus]:
        return self._get_payment

    def list_payment_links(self) -> Query[ListPaymentLinksInput, PaymentLinkPage]:
        return self._list_payment_links

    def get_payment_link(self) -> Query[GetPaymentLinkInput, PaymentLinkSummary]:
        return self._get_payment_link

    def create_payment_link(self) -> Mutation[CreatePaymentLinkInput, PaymentLinkSummary]:
        return self._create_payment_link

    def cancel_payment_link(self) -> Mutation[CancelPaymentLinkInput, PaymentLinkSummary]:
        return self._cancel_payment_link

    def list_refunds(self) -> Query[ListRefundsInput, RefundPage]:
        return self._list_refunds

    def get_refund(self) -> Query[GetRefundInput, RefundStatus]:
        return self._get_refund

    def create_normal_refund(self) -> Mutation[CreateNormalRefundInput, RefundStatus]:
        return self._create_normal_refund

    def list_payments(self) -> Query[ListPaymentsInput, PaymentPage]:
        return self._list_payments

    def capture_payment(self) -> Mutation[CapturePaymentInput, PaymentStatus]:
        return self._capture_payment

    def list_orders(self) -> Query[ListOrdersInput, OrderPage]:
        return self._list_orders

    def get_order(self) -> Query[GetOrderInput, OrderSummary]:
        return self._get_order

    def create_order(self) -> Mutation[CreateOrderInput, OrderSummary]:
        return self._create_order

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "razorpay.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Razorpay connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.razorpay.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Razorpay client is required")
    return Connection(reference, client.get_payment(), client.list_payment_links(), client.get_payment_link(), client.create_payment_link(), client.cancel_payment_link(), client.list_refunds(), client.get_refund(), client.create_normal_refund(), client.list_payments(), client.capture_payment(), client.list_orders(), client.get_order(), client.create_order(), client)

setattr(new_connection, '__module__', 'dex_connectors.razorpay.connection')


def new_connection_with_operations(
    get_payment: Query[GetPaymentInput, PaymentStatus],
    list_payment_links: Query[ListPaymentLinksInput, PaymentLinkPage],
    get_payment_link: Query[GetPaymentLinkInput, PaymentLinkSummary],
    create_payment_link: Mutation[CreatePaymentLinkInput, PaymentLinkSummary],
    cancel_payment_link: Mutation[CancelPaymentLinkInput, PaymentLinkSummary],
    list_refunds: Query[ListRefundsInput, RefundPage],
    get_refund: Query[GetRefundInput, RefundStatus],
    create_normal_refund: Mutation[CreateNormalRefundInput, RefundStatus],
    list_payments: Query[ListPaymentsInput, PaymentPage],
    capture_payment: Mutation[CapturePaymentInput, PaymentStatus],
    list_orders: Query[ListOrdersInput, OrderPage],
    get_order: Query[GetOrderInput, OrderSummary],
    create_order: Mutation[CreateOrderInput, OrderSummary],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_payment, list_payment_links, get_payment_link, create_payment_link, cancel_payment_link, list_refunds, get_refund, create_normal_refund, list_payments, capture_payment, list_orders, get_order, create_order)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.razorpay.connection')


class CredentialMaterialError(ValueError):
    "Stored Razorpay credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Razorpay stored credential does not match the connector credential fields")
        if set(material) - set(('key_id', 'key_secret')):
            raise CredentialMaterialError("Razorpay stored credential does not match the connector credential fields")
        key_id = material.get("key_id")
        if key_id is not None and not (isinstance(key_id, str)):
            raise CredentialMaterialError("Razorpay credential key_id has an invalid type")
        key_secret = material.get("key_secret")
        if key_secret is not None and not (isinstance(key_secret, str)):
            raise CredentialMaterialError("Razorpay credential key_secret has an invalid type")
        if not key_id:
            raise CredentialMaterialError("Razorpay credential key_id is required")
        if not key_secret:
            raise CredentialMaterialError("Razorpay credential key_secret is required")
        return Credentials(SecretString(key_id), SecretString(key_secret))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Razorpay connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Razorpay project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Razorpay project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.razorpay.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Razorpay configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Razorpay configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Razorpay configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Razorpay configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
