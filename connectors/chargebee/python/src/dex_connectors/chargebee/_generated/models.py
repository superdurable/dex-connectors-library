# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# GetSubscriptionInput selects a subscription by its non-secret Chargebee ID.
@dataclass(frozen=True, slots=True)
class GetSubscriptionInput:
    # SubscriptionID is the ID shown in Chargebee Subscriptions or returned by the API.
    subscription_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriptionId'})


setattr(GetSubscriptionInput, '__module__', 'dex_connectors.chargebee.models')


# SubscriptionStatus excludes customer and payment details.
@dataclass(frozen=True, slots=True)
class SubscriptionStatus:
    # ID is the Chargebee subscription ID.
    id: str = ''
    # CurrencyCode is the subscription's ISO 4217 currency.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})
    # Status is the subscription state such as active.
    status: str = ''


setattr(SubscriptionStatus, '__module__', 'dex_connectors.chargebee.models')


# ListSubscriptionsInput selects one page of subscriptions.
@dataclass(frozen=True, slots=True)
class ListSubscriptionsInput:
    # Limit is 1 to 100; zero uses the provider default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is Chargebee's opaque next_offset; blank begins at the first page.
    offset: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSubscriptionsInput, '__module__', 'dex_connectors.chargebee.models')


# SubscriptionPage contains selected subscription status and a pagination token.
@dataclass(frozen=True, slots=True)
class SubscriptionPage:
    # Subscriptions contains this page's selected subscriptions.
    subscriptions: tuple[SubscriptionStatus, ...] = ()
    # NextOffset is passed to the next request; blank means no more pages.
    next_offset: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextOffset', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'subscriptions', _replace_nil_slices(self.subscriptions, 1))


SubscriptionPage.__annotations__['subscriptions'] = tuple[SubscriptionStatus, ...] | None
SubscriptionPage.__dataclass_fields__['subscriptions'].type = tuple[SubscriptionStatus, ...] | None
setattr(SubscriptionPage, '__module__', 'dex_connectors.chargebee.models')


# GetCustomerInput selects one customer by ID.
@dataclass(frozen=True, slots=True)
class GetCustomerInput:
    # CustomerID is the ID shown in Chargebee Customers or returned by the API.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})


setattr(GetCustomerInput, '__module__', 'dex_connectors.chargebee.models')


# CustomerIdentity excludes cards, balances, and billing addresses.
@dataclass(frozen=True, slots=True)
class CustomerIdentity:
    # ID is the Chargebee customer ID.
    id: str = ''
    # Email is the customer's email when configured; it may be blank.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(CustomerIdentity, '__module__', 'dex_connectors.chargebee.models')


# ListCustomersInput selects one page of customers.
@dataclass(frozen=True, slots=True)
class ListCustomersInput:
    # Limit is 1 to 100; zero uses the provider default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is Chargebee's opaque next_offset; blank begins at the first page.
    offset: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListCustomersInput, '__module__', 'dex_connectors.chargebee.models')


# CustomerPage contains customer identities and a pagination token.
@dataclass(frozen=True, slots=True)
class CustomerPage:
    # Customers contains this page's customers without billing data.
    customers: tuple[CustomerIdentity, ...] = ()
    # NextOffset is passed to the next request; blank means no more pages.
    next_offset: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextOffset', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'customers', _replace_nil_slices(self.customers, 1))


CustomerPage.__annotations__['customers'] = tuple[CustomerIdentity, ...] | None
CustomerPage.__dataclass_fields__['customers'].type = tuple[CustomerIdentity, ...] | None
setattr(CustomerPage, '__module__', 'dex_connectors.chargebee.models')


# GetInvoiceInput selects one invoice by ID.
@dataclass(frozen=True, slots=True)
class GetInvoiceInput:
    # InvoiceID is the ID shown in Chargebee Invoices or returned by the API.
    invoice_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'invoiceId'})


setattr(GetInvoiceInput, '__module__', 'dex_connectors.chargebee.models')


# InvoiceStatus contains selected invoice fields without payment details.
@dataclass(frozen=True, slots=True)
class InvoiceStatus:
    # ID is the Chargebee invoice ID.
    id: str = ''
    # Status is the provider state, such as paid or payment_due.
    status: str = ''
    # CurrencyCode is the invoice's three-letter ISO 4217 currency.
    currency_code: str = _dataclass_field(default='', metadata={'dex_json_name': 'currencyCode'})
    # Total is the invoice total in the currency's minor unit.
    total: int = 0


setattr(InvoiceStatus, '__module__', 'dex_connectors.chargebee.models')


# ListInvoicesInput selects one page of invoices.
@dataclass(frozen=True, slots=True)
class ListInvoicesInput:
    # Limit is 1 to 100; zero uses the provider default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is Chargebee's opaque next_offset; blank begins at the first page.
    offset: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListInvoicesInput, '__module__', 'dex_connectors.chargebee.models')


# InvoicePage contains selected invoice status and a pagination token.
@dataclass(frozen=True, slots=True)
class InvoicePage:
    # Invoices contains this page's selected invoices.
    invoices: tuple[InvoiceStatus, ...] = ()
    # NextOffset is passed to the next request; blank means no more pages.
    next_offset: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextOffset', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'invoices', _replace_nil_slices(self.invoices, 1))


InvoicePage.__annotations__['invoices'] = tuple[InvoiceStatus, ...] | None
InvoicePage.__dataclass_fields__['invoices'].type = tuple[InvoiceStatus, ...] | None
setattr(InvoicePage, '__module__', 'dex_connectors.chargebee.models')


# GetEventInput selects one recent Chargebee event by ID.
@dataclass(frozen=True, slots=True)
class GetEventInput:
    # EventID is the ID shown in Chargebee Events or returned by listEvents.
    event_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventId'})


setattr(GetEventInput, '__module__', 'dex_connectors.chargebee.models')


# EventSummary excludes event content, user identity, and payment details.
@dataclass(frozen=True, slots=True)
class EventSummary:
    # ID is the Chargebee event ID.
    id: str = ''
    # EventType identifies the business event.
    event_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventType'})
    # OccurredAt is the event time in Unix seconds.
    occurred_at: int = _dataclass_field(default=0, metadata={'dex_json_name': 'occurredAt'})


setattr(EventSummary, '__module__', 'dex_connectors.chargebee.models')


# ListEventsInput selects one page of Chargebee events.
@dataclass(frozen=True, slots=True)
class ListEventsInput:
    # Limit is 1 to 100; zero uses the provider default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is Chargebee's opaque next_offset; blank begins at the first page.
    offset: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListEventsInput, '__module__', 'dex_connectors.chargebee.models')


# EventPage contains selected event metadata and a pagination token.
@dataclass(frozen=True, slots=True)
class EventPage:
    # Events contains this page's event summaries.
    events: tuple[EventSummary, ...] = ()
    # NextOffset is passed to the next request; blank means no more pages.
    next_offset: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextOffset', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'events', _replace_nil_slices(self.events, 1))


EventPage.__annotations__['events'] = tuple[EventSummary, ...] | None
EventPage.__dataclass_fields__['events'].type = tuple[EventSummary, ...] | None
setattr(EventPage, '__module__', 'dex_connectors.chargebee.models')
