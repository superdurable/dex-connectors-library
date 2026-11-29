# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Named Chargebee operations, including partial bindings for scripted applications."""

import httpx
from dex_connectors.sdk import ConnectionRef, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated import connection as generated
from ._generated import definitions
from .client import Client
from .models import (
    CustomerIdentity,
    CustomerPage,
    EventPage,
    EventSummary,
    GetCustomerInput,
    GetEventInput,
    GetInvoiceInput,
    GetSubscriptionInput,
    InvoicePage,
    InvoiceStatus,
    ListCustomersInput,
    ListEventsInput,
    ListInvoicesInput,
    ListSubscriptionsInput,
    SubscriptionPage,
    SubscriptionStatus,
)


class Connection:
    """Hold the operations bound to one Chargebee connection outside Flow state."""

    __slots__ = (
        "reference",
        "_client",
        "_get_subscription",
        "_list_subscriptions",
        "_get_customer",
        "_list_customers",
        "_get_invoice",
        "_list_invoices",
        "_get_event",
        "_list_events",
    )

    def __init__(
        self,
        reference: ConnectionRef,
        get_subscription: Query[GetSubscriptionInput, SubscriptionStatus],
        client: Client | None = None,
        *,
        list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage] | None = None,
        get_customer: Query[GetCustomerInput, CustomerIdentity] | None = None,
        list_customers: Query[ListCustomersInput, CustomerPage] | None = None,
        get_invoice: Query[GetInvoiceInput, InvoiceStatus] | None = None,
        list_invoices: Query[ListInvoicesInput, InvoicePage] | None = None,
        get_event: Query[GetEventInput, EventSummary] | None = None,
        list_events: Query[ListEventsInput, EventPage] | None = None,
    ) -> None:
        """Bind subscription lookup and any additional resource queries supplied by the application."""
        reference.validate()
        if reference.provider != "chargebee" or get_subscription is None:
            raise ValueError("Chargebee connection and subscription Query are required")
        self.reference = reference
        self._client = client
        if get_subscription.definition().operation != definitions.GET_SUBSCRIPTION_DEFINITION.operation:
            raise ValueError("Chargebee getSubscription identity differs")
        self._get_subscription = get_subscription
        if (
            list_subscriptions is not None
            and list_subscriptions.definition().operation
            != definitions.LIST_SUBSCRIPTIONS_DEFINITION.operation
        ):
            raise ValueError("Chargebee listSubscriptions identity differs")
        self._list_subscriptions = list_subscriptions
        if (
            get_customer is not None
            and get_customer.definition().operation != definitions.GET_CUSTOMER_DEFINITION.operation
        ):
            raise ValueError("Chargebee getCustomer identity differs")
        self._get_customer = get_customer
        if (
            list_customers is not None
            and list_customers.definition().operation != definitions.LIST_CUSTOMERS_DEFINITION.operation
        ):
            raise ValueError("Chargebee listCustomers identity differs")
        self._list_customers = list_customers
        if (
            get_invoice is not None
            and get_invoice.definition().operation != definitions.GET_INVOICE_DEFINITION.operation
        ):
            raise ValueError("Chargebee getInvoice identity differs")
        self._get_invoice = get_invoice
        if (
            list_invoices is not None
            and list_invoices.definition().operation != definitions.LIST_INVOICES_DEFINITION.operation
        ):
            raise ValueError("Chargebee listInvoices identity differs")
        self._list_invoices = list_invoices
        if (
            get_event is not None
            and get_event.definition().operation != definitions.GET_EVENT_DEFINITION.operation
        ):
            raise ValueError("Chargebee getEvent identity differs")
        self._get_event = get_event
        if (
            list_events is not None
            and list_events.definition().operation != definitions.LIST_EVENTS_DEFINITION.operation
        ):
            raise ValueError("Chargebee listEvents identity differs")
        self._list_events = list_events

    def get_subscription(self) -> Query[GetSubscriptionInput, SubscriptionStatus]:
        """Return the bound getSubscription Query."""
        return self._get_subscription

    def list_subscriptions(self) -> Query[ListSubscriptionsInput, SubscriptionPage]:
        """Return the bound listSubscriptions Query."""
        if self._list_subscriptions is None:
            raise ValueError("Chargebee listSubscriptions is not bound")
        return self._list_subscriptions

    def get_customer(self) -> Query[GetCustomerInput, CustomerIdentity]:
        """Return the bound getCustomer Query."""
        if self._get_customer is None:
            raise ValueError("Chargebee getCustomer is not bound")
        return self._get_customer

    def list_customers(self) -> Query[ListCustomersInput, CustomerPage]:
        """Return the bound listCustomers Query."""
        if self._list_customers is None:
            raise ValueError("Chargebee listCustomers is not bound")
        return self._list_customers

    def get_invoice(self) -> Query[GetInvoiceInput, InvoiceStatus]:
        """Return the bound getInvoice Query."""
        if self._get_invoice is None:
            raise ValueError("Chargebee getInvoice is not bound")
        return self._get_invoice

    def list_invoices(self) -> Query[ListInvoicesInput, InvoicePage]:
        """Return the bound listInvoices Query."""
        if self._list_invoices is None:
            raise ValueError("Chargebee listInvoices is not bound")
        return self._list_invoices

    def get_event(self) -> Query[GetEventInput, EventSummary]:
        """Return the bound getEvent Query."""
        if self._get_event is None:
            raise ValueError("Chargebee getEvent is not bound")
        return self._get_event

    def list_events(self) -> Query[ListEventsInput, EventPage]:
        """Return the bound listEvents Query."""
        if self._list_events is None:
            raise ValueError("Chargebee listEvents is not bound")
        return self._list_events

    async def aclose(self) -> None:
        """Release the provider transport when owned by this connection."""
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "chargebee.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Chargebee connections cannot be serialized")


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all provider reads to the named connection."""
    if client is None:
        raise ValueError("Chargebee client is required")
    return Connection(
        reference,
        client.get_subscription(),
        client,
        list_subscriptions=client.list_subscriptions(),
        get_customer=client.get_customer(),
        list_customers=client.list_customers(),
        get_invoice=client.get_invoice(),
        list_invoices=client.list_invoices(),
        get_event=client.get_event(),
        list_events=client.list_events(),
    )


def new_connection_with_operations(
    get_subscription: Query[GetSubscriptionInput, SubscriptionStatus],
    reference: ConnectionRef,
    *,
    list_subscriptions: Query[ListSubscriptionsInput, SubscriptionPage] | None = None,
    get_customer: Query[GetCustomerInput, CustomerIdentity] | None = None,
    list_customers: Query[ListCustomersInput, CustomerPage] | None = None,
    get_invoice: Query[GetInvoiceInput, InvoiceStatus] | None = None,
    list_invoices: Query[ListInvoicesInput, InvoicePage] | None = None,
    get_event: Query[GetEventInput, EventSummary] | None = None,
    list_events: Query[ListEventsInput, EventPage] | None = None,
) -> Connection:
    """Bind supplied Queries, retaining the positional subscription-only API."""
    return Connection(
        reference,
        get_subscription,
        list_subscriptions=list_subscriptions,
        get_customer=get_customer,
        list_customers=list_customers,
        get_invoice=get_invoice,
        list_invoices=list_invoices,
        get_event=get_event,
        list_events=list_events,
    )


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Load settings and bind a per-call project credential source."""
    bound = generated.new_project_connection(project, connection_name, http_client)
    return Connection(
        bound.reference,
        bound.get_subscription(),
        bound._client,
        list_subscriptions=bound.list_subscriptions(),
        get_customer=bound.get_customer(),
        list_customers=bound.list_customers(),
        get_invoice=bound.get_invoice(),
        list_invoices=bound.list_invoices(),
        get_event=bound.get_event(),
        list_events=bound.list_events(),
    )
