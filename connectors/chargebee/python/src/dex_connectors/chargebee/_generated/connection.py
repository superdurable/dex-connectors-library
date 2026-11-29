# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_CUSTOMER_DEFINITION, GET_EVENT_DEFINITION, GET_INVOICE_DEFINITION, GET_SUBSCRIPTION_DEFINITION, LIST_CUSTOMERS_DEFINITION, LIST_EVENTS_DEFINITION, LIST_INVOICES_DEFINITION, LIST_SUBSCRIPTIONS_DEFINITION
from ..models import CustomerIdentity, CustomerPage, EventPage, EventSummary, GetCustomerInput, GetEventInput, GetInvoiceInput, GetSubscriptionInput, InvoicePage, InvoiceStatus, ListCustomersInput, ListEventsInput, ListInvoicesInput, ListSubscriptionsInput, SubscriptionPage, SubscriptionStatus

class Connection:

    __slots__ = ('_get_subscription', '_list_subscriptions', '_get_customer', '_list_customers', '_get_invoice', '_list_invoices', '_get_event', '_list_events', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_subscription: Query[GetSubscriptionInput, SubscriptionStatus],
        list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage],
        get_customer: Query[GetCustomerInput, CustomerIdentity],
        list_customers: Query[ListCustomersInput, CustomerPage],
        get_invoice: Query[GetInvoiceInput, InvoiceStatus],
        list_invoices: Query[ListInvoicesInput, InvoicePage],
        get_event: Query[GetEventInput, EventSummary],
        list_events: Query[ListEventsInput, EventPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_subscription is None or list_subscriptions is None or get_customer is None or list_customers is None or get_invoice is None or list_invoices is None or get_event is None or list_events is None:
            raise ValueError("Chargebee connection provider and operations are required")
        if get_subscription.definition().operation != GET_SUBSCRIPTION_DEFINITION.operation:
            raise ValueError("Chargebee connection operation identity differs")
        if list_subscriptions.definition().operation != LIST_SUBSCRIPTIONS_DEFINITION.operation:
            raise ValueError("Chargebee connection operation identity differs")
        if get_customer.definition().operation != GET_CUSTOMER_DEFINITION.operation:
            raise ValueError("Chargebee connection operation identity differs")
        if list_customers.definition().operation != LIST_CUSTOMERS_DEFINITION.operation:
            raise ValueError("Chargebee connection operation identity differs")
        if get_invoice.definition().operation != GET_INVOICE_DEFINITION.operation:
            raise ValueError("Chargebee connection operation identity differs")
        if list_invoices.definition().operation != LIST_INVOICES_DEFINITION.operation:
            raise ValueError("Chargebee connection operation identity differs")
        if get_event.definition().operation != GET_EVENT_DEFINITION.operation:
            raise ValueError("Chargebee connection operation identity differs")
        if list_events.definition().operation != LIST_EVENTS_DEFINITION.operation:
            raise ValueError("Chargebee connection operation identity differs")
        self.reference = reference
        self._get_subscription = get_subscription
        self._list_subscriptions = list_subscriptions
        self._get_customer = get_customer
        self._list_customers = list_customers
        self._get_invoice = get_invoice
        self._list_invoices = list_invoices
        self._get_event = get_event
        self._list_events = list_events
        self._client = client

    def get_subscription(self) -> Query[GetSubscriptionInput, SubscriptionStatus]:
        return self._get_subscription

    def list_subscriptions(self) -> Query[ListSubscriptionsInput, SubscriptionPage]:
        return self._list_subscriptions

    def get_customer(self) -> Query[GetCustomerInput, CustomerIdentity]:
        return self._get_customer

    def list_customers(self) -> Query[ListCustomersInput, CustomerPage]:
        return self._list_customers

    def get_invoice(self) -> Query[GetInvoiceInput, InvoiceStatus]:
        return self._get_invoice

    def list_invoices(self) -> Query[ListInvoicesInput, InvoicePage]:
        return self._list_invoices

    def get_event(self) -> Query[GetEventInput, EventSummary]:
        return self._get_event

    def list_events(self) -> Query[ListEventsInput, EventPage]:
        return self._list_events

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "chargebee.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Chargebee connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.chargebee.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Chargebee client is required")
    return Connection(reference, client.get_subscription(), client.list_subscriptions(), client.get_customer(), client.list_customers(), client.get_invoice(), client.list_invoices(), client.get_event(), client.list_events(), client)

setattr(new_connection, '__module__', 'dex_connectors.chargebee.connection')


def new_connection_with_operations(
    get_subscription: Query[GetSubscriptionInput, SubscriptionStatus],
    list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage],
    get_customer: Query[GetCustomerInput, CustomerIdentity],
    list_customers: Query[ListCustomersInput, CustomerPage],
    get_invoice: Query[GetInvoiceInput, InvoiceStatus],
    list_invoices: Query[ListInvoicesInput, InvoicePage],
    get_event: Query[GetEventInput, EventSummary],
    list_events: Query[ListEventsInput, EventPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_subscription, list_subscriptions, get_customer, list_customers, get_invoice, list_invoices, get_event, list_events)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.chargebee.connection')


class CredentialMaterialError(ValueError):
    "Stored Chargebee credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Chargebee stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Chargebee stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Chargebee credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Chargebee credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Chargebee connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Chargebee project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Chargebee project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.chargebee.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Chargebee configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Chargebee configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    else:
        raise ValueError("Chargebee configuration baseUrl is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Chargebee configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Chargebee configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
