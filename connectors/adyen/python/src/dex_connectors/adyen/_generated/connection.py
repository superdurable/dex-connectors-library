# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CANCEL_PAYMENT_DEFINITION, CAPTURE_PAYMENT_DEFINITION, CREATE_PAYMENT_LINK_DEFINITION, EXPIRE_PAYMENT_LINK_DEFINITION, GET_PAYMENT_LINK_DEFINITION, LIST_PAYMENT_METHODS_DEFINITION, LOOKUP_CARD_BRANDS_BY_BIN_DEFINITION, REFUND_PAYMENT_DEFINITION, REVERSE_PAYMENT_DEFINITION, UPDATE_AUTHORISED_AMOUNT_DEFINITION
from ..models import CardBrands, CreatePaymentLinkInput, CreatedPaymentLink, ExpirePaymentLinkInput, GetPaymentLinkInput, ListPaymentMethodsInput, LookupCardBrandsByBINInput, PaymentLinkStatus, PaymentMethodPage, PaymentModificationInput, PaymentModificationReceipt, PaymentReferenceModificationInput

class Connection:

    __slots__ = ('_get_payment_link', '_lookup_card_brands_by_bin', '_capture_payment', '_cancel_payment', '_refund_payment', '_reverse_payment', '_update_authorised_amount', '_list_payment_methods', '_create_payment_link', '_expire_payment_link', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_payment_link: Query[GetPaymentLinkInput, PaymentLinkStatus],
        lookup_card_brands_by_bin: Query[LookupCardBrandsByBINInput, CardBrands],
        capture_payment: Mutation[PaymentModificationInput, PaymentModificationReceipt],
        cancel_payment: Mutation[PaymentReferenceModificationInput, PaymentModificationReceipt],
        refund_payment: Mutation[PaymentModificationInput, PaymentModificationReceipt],
        reverse_payment: Mutation[PaymentReferenceModificationInput, PaymentModificationReceipt],
        update_authorised_amount: Mutation[PaymentModificationInput, PaymentModificationReceipt],
        list_payment_methods: Query[ListPaymentMethodsInput, PaymentMethodPage],
        create_payment_link: Mutation[CreatePaymentLinkInput, CreatedPaymentLink],
        expire_payment_link: Mutation[ExpirePaymentLinkInput, PaymentLinkStatus],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_payment_link is None or lookup_card_brands_by_bin is None or capture_payment is None or cancel_payment is None or refund_payment is None or reverse_payment is None or update_authorised_amount is None or list_payment_methods is None or create_payment_link is None or expire_payment_link is None:
            raise ValueError("Adyen connection provider and operations are required")
        if get_payment_link.definition().operation != GET_PAYMENT_LINK_DEFINITION.operation:
            raise ValueError("Adyen connection operation identity differs")
        if lookup_card_brands_by_bin.definition().operation != LOOKUP_CARD_BRANDS_BY_BIN_DEFINITION.operation:
            raise ValueError("Adyen connection operation identity differs")
        if capture_payment.definition().operation != CAPTURE_PAYMENT_DEFINITION.operation:
            raise ValueError("Adyen connection operation identity differs")
        if cancel_payment.definition().operation != CANCEL_PAYMENT_DEFINITION.operation:
            raise ValueError("Adyen connection operation identity differs")
        if refund_payment.definition().operation != REFUND_PAYMENT_DEFINITION.operation:
            raise ValueError("Adyen connection operation identity differs")
        if reverse_payment.definition().operation != REVERSE_PAYMENT_DEFINITION.operation:
            raise ValueError("Adyen connection operation identity differs")
        if update_authorised_amount.definition().operation != UPDATE_AUTHORISED_AMOUNT_DEFINITION.operation:
            raise ValueError("Adyen connection operation identity differs")
        if list_payment_methods.definition().operation != LIST_PAYMENT_METHODS_DEFINITION.operation:
            raise ValueError("Adyen connection operation identity differs")
        if create_payment_link.definition().operation != CREATE_PAYMENT_LINK_DEFINITION.operation:
            raise ValueError("Adyen connection operation identity differs")
        if expire_payment_link.definition().operation != EXPIRE_PAYMENT_LINK_DEFINITION.operation:
            raise ValueError("Adyen connection operation identity differs")
        self.reference = reference
        self._get_payment_link = get_payment_link
        self._lookup_card_brands_by_bin = lookup_card_brands_by_bin
        self._capture_payment = capture_payment
        self._cancel_payment = cancel_payment
        self._refund_payment = refund_payment
        self._reverse_payment = reverse_payment
        self._update_authorised_amount = update_authorised_amount
        self._list_payment_methods = list_payment_methods
        self._create_payment_link = create_payment_link
        self._expire_payment_link = expire_payment_link
        self._client = client

    def get_payment_link(self) -> Query[GetPaymentLinkInput, PaymentLinkStatus]:
        return self._get_payment_link

    def lookup_card_brands_by_bin(self) -> Query[LookupCardBrandsByBINInput, CardBrands]:
        return self._lookup_card_brands_by_bin

    def capture_payment(self) -> Mutation[PaymentModificationInput, PaymentModificationReceipt]:
        return self._capture_payment

    def cancel_payment(self) -> Mutation[PaymentReferenceModificationInput, PaymentModificationReceipt]:
        return self._cancel_payment

    def refund_payment(self) -> Mutation[PaymentModificationInput, PaymentModificationReceipt]:
        return self._refund_payment

    def reverse_payment(self) -> Mutation[PaymentReferenceModificationInput, PaymentModificationReceipt]:
        return self._reverse_payment

    def update_authorised_amount(self) -> Mutation[PaymentModificationInput, PaymentModificationReceipt]:
        return self._update_authorised_amount

    def list_payment_methods(self) -> Query[ListPaymentMethodsInput, PaymentMethodPage]:
        return self._list_payment_methods

    def create_payment_link(self) -> Mutation[CreatePaymentLinkInput, CreatedPaymentLink]:
        return self._create_payment_link

    def expire_payment_link(self) -> Mutation[ExpirePaymentLinkInput, PaymentLinkStatus]:
        return self._expire_payment_link

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "adyen.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Adyen connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.adyen.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Adyen client is required")
    return Connection(reference, client.get_payment_link(), client.lookup_card_brands_by_bin(), client.capture_payment(), client.cancel_payment(), client.refund_payment(), client.reverse_payment(), client.update_authorised_amount(), client.list_payment_methods(), client.create_payment_link(), client.expire_payment_link(), client)

setattr(new_connection, '__module__', 'dex_connectors.adyen.connection')


def new_connection_with_operations(
    get_payment_link: Query[GetPaymentLinkInput, PaymentLinkStatus],
    lookup_card_brands_by_bin: Query[LookupCardBrandsByBINInput, CardBrands],
    capture_payment: Mutation[PaymentModificationInput, PaymentModificationReceipt],
    cancel_payment: Mutation[PaymentReferenceModificationInput, PaymentModificationReceipt],
    refund_payment: Mutation[PaymentModificationInput, PaymentModificationReceipt],
    reverse_payment: Mutation[PaymentReferenceModificationInput, PaymentModificationReceipt],
    update_authorised_amount: Mutation[PaymentModificationInput, PaymentModificationReceipt],
    list_payment_methods: Query[ListPaymentMethodsInput, PaymentMethodPage],
    create_payment_link: Mutation[CreatePaymentLinkInput, CreatedPaymentLink],
    expire_payment_link: Mutation[ExpirePaymentLinkInput, PaymentLinkStatus],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_payment_link, lookup_card_brands_by_bin, capture_payment, cancel_payment, refund_payment, reverse_payment, update_authorised_amount, list_payment_methods, create_payment_link, expire_payment_link)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.adyen.connection')


class CredentialMaterialError(ValueError):
    "Stored Adyen credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Adyen stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Adyen stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Adyen credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Adyen credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Adyen connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Adyen project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Adyen project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.adyen.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Adyen configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Adyen configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Adyen configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Adyen configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
