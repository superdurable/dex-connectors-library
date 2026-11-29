# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CustomerIdentity, CustomerPage, EventPage, EventSummary, GetCustomerInput, GetEventInput, GetInvoiceInput, GetSubscriptionInput, InvoicePage, InvoiceStatus, ListCustomersInput, ListEventsInput, ListInvoicesInput, ListSubscriptionsInput, SubscriptionPage, SubscriptionStatus
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_CUSTOMER_DEFINITION, GET_EVENT_DEFINITION, GET_INVOICE_DEFINITION, GET_SUBSCRIPTION_DEFINITION, INVALID_RESPONSE, LISTED, LIST_CUSTOMERS_DEFINITION, LIST_EVENTS_DEFINITION, LIST_INVOICES_DEFINITION, LIST_SUBSCRIPTIONS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def get_subscription_found(value: SubscriptionStatus, failure: Failure | None = None) -> Case[SubscriptionStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_subscription_found, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_subscription_not_found(value: SubscriptionStatus, failure: Failure | None = None) -> Case[SubscriptionStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_subscription_not_found, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_subscription_provider_rejected(value: SubscriptionStatus, failure: Failure | None = None) -> Case[SubscriptionStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_subscription_provider_rejected, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_subscription_invalid_response(value: SubscriptionStatus, failure: Failure | None = None) -> Case[SubscriptionStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_subscription_invalid_response, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_subscription_defect(value: SubscriptionStatus, failure: Failure | None = None) -> Case[SubscriptionStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_subscription_defect, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_subscription_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_subscription_retry, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_subscription_found_default() -> Case[SubscriptionStatus]:
    return Case.branch_result(FOUND, SubscriptionStatus(id='sub_123456', currency_code='USD', status='active'))

setattr(get_subscription_found_default, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_subscriptions_listed(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_subscriptions_listed, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_subscriptions_provider_rejected(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_subscriptions_provider_rejected, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_subscriptions_invalid_response(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_subscriptions_invalid_response, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_subscriptions_defect(value: SubscriptionPage, failure: Failure | None = None) -> Case[SubscriptionPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_subscriptions_defect, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_subscriptions_retry(failure: Failure, after_seconds: float = 0) -> Case[SubscriptionPage]:
    return Case.retry(failure, after_seconds)

setattr(list_subscriptions_retry, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_subscriptions_listed_default() -> Case[SubscriptionPage]:
    return Case.branch_result(LISTED, SubscriptionPage(subscriptions=(SubscriptionStatus(id='sub_123456', currency_code='USD', status='active'),), next_offset='next-page'))

setattr(list_subscriptions_listed_default, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_customer_found(value: CustomerIdentity, failure: Failure | None = None) -> Case[CustomerIdentity]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_customer_found, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_customer_not_found(value: CustomerIdentity, failure: Failure | None = None) -> Case[CustomerIdentity]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_customer_not_found, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_customer_provider_rejected(value: CustomerIdentity, failure: Failure | None = None) -> Case[CustomerIdentity]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_customer_provider_rejected, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_customer_invalid_response(value: CustomerIdentity, failure: Failure | None = None) -> Case[CustomerIdentity]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_customer_invalid_response, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_customer_defect(value: CustomerIdentity, failure: Failure | None = None) -> Case[CustomerIdentity]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_customer_defect, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_customer_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerIdentity]:
    return Case.retry(failure, after_seconds)

setattr(get_customer_retry, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_customer_found_default() -> Case[CustomerIdentity]:
    return Case.branch_result(FOUND, CustomerIdentity(id='customer-1', email='member@example.com'))

setattr(get_customer_found_default, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_customers_listed(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_customers_listed, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_customers_provider_rejected(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_customers_provider_rejected, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_customers_invalid_response(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_customers_invalid_response, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_customers_defect(value: CustomerPage, failure: Failure | None = None) -> Case[CustomerPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_customers_defect, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_customers_retry(failure: Failure, after_seconds: float = 0) -> Case[CustomerPage]:
    return Case.retry(failure, after_seconds)

setattr(list_customers_retry, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_customers_listed_default() -> Case[CustomerPage]:
    return Case.branch_result(LISTED, CustomerPage(customers=(CustomerIdentity(id='customer-1', email='member@example.com'),), next_offset='next-page'))

setattr(list_customers_listed_default, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_invoice_found(value: InvoiceStatus, failure: Failure | None = None) -> Case[InvoiceStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_invoice_found, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_invoice_not_found(value: InvoiceStatus, failure: Failure | None = None) -> Case[InvoiceStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_invoice_not_found, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_invoice_provider_rejected(value: InvoiceStatus, failure: Failure | None = None) -> Case[InvoiceStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_invoice_provider_rejected, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_invoice_invalid_response(value: InvoiceStatus, failure: Failure | None = None) -> Case[InvoiceStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_invoice_invalid_response, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_invoice_defect(value: InvoiceStatus, failure: Failure | None = None) -> Case[InvoiceStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_invoice_defect, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_invoice_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoiceStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_invoice_retry, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_invoice_found_default() -> Case[InvoiceStatus]:
    return Case.branch_result(FOUND, InvoiceStatus(id='invoice-1', status='paid', currency_code='USD', total=1000))

setattr(get_invoice_found_default, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_invoices_listed(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_invoices_listed, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_invoices_provider_rejected(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_invoices_provider_rejected, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_invoices_invalid_response(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_invoices_invalid_response, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_invoices_defect(value: InvoicePage, failure: Failure | None = None) -> Case[InvoicePage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_invoices_defect, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_invoices_retry(failure: Failure, after_seconds: float = 0) -> Case[InvoicePage]:
    return Case.retry(failure, after_seconds)

setattr(list_invoices_retry, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_invoices_listed_default() -> Case[InvoicePage]:
    return Case.branch_result(LISTED, InvoicePage(invoices=(InvoiceStatus(id='invoice-1', status='paid', currency_code='USD', total=1000),), next_offset='next-page'))

setattr(list_invoices_listed_default, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_event_found(value: EventSummary, failure: Failure | None = None) -> Case[EventSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_event_found, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_event_not_found(value: EventSummary, failure: Failure | None = None) -> Case[EventSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_event_not_found, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_event_provider_rejected(value: EventSummary, failure: Failure | None = None) -> Case[EventSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_event_provider_rejected, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_event_invalid_response(value: EventSummary, failure: Failure | None = None) -> Case[EventSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_event_invalid_response, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_event_defect(value: EventSummary, failure: Failure | None = None) -> Case[EventSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_event_defect, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_event_retry(failure: Failure, after_seconds: float = 0) -> Case[EventSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_event_retry, '__module__', "dex_connectors.chargebee.chargebeemock")

def get_event_found_default() -> Case[EventSummary]:
    return Case.branch_result(FOUND, EventSummary(id='ev_123456', event_type='subscription_created', occurred_at=1702645601))

setattr(get_event_found_default, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_events_listed(value: EventPage, failure: Failure | None = None) -> Case[EventPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_events_listed, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_events_provider_rejected(value: EventPage, failure: Failure | None = None) -> Case[EventPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_events_provider_rejected, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_events_invalid_response(value: EventPage, failure: Failure | None = None) -> Case[EventPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_events_invalid_response, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_events_defect(value: EventPage, failure: Failure | None = None) -> Case[EventPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_events_defect, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_events_retry(failure: Failure, after_seconds: float = 0) -> Case[EventPage]:
    return Case.retry(failure, after_seconds)

setattr(list_events_retry, '__module__', "dex_connectors.chargebee.chargebeemock")

def list_events_listed_default() -> Case[EventPage]:
    return Case.branch_result(LISTED, EventPage(events=(EventSummary(id='ev_123456', event_type='subscription_created', occurred_at=1702645601),), next_offset='next-page'))

setattr(list_events_listed_default, '__module__', "dex_connectors.chargebee.chargebeemock")


class Mock:

    def __init__(self, connection_name: str = "chargebee") -> None:
        self.get_subscription_script: Query[GetSubscriptionInput, SubscriptionStatus] = Query(GET_SUBSCRIPTION_DEFINITION)
        self.get_subscription_script.default(get_subscription_found_default())
        self.list_subscriptions_script: Query[ListSubscriptionsInput, SubscriptionPage] = Query(LIST_SUBSCRIPTIONS_DEFINITION)
        self.list_subscriptions_script.default(list_subscriptions_listed_default())
        self.get_customer_script: Query[GetCustomerInput, CustomerIdentity] = Query(GET_CUSTOMER_DEFINITION)
        self.get_customer_script.default(get_customer_found_default())
        self.list_customers_script: Query[ListCustomersInput, CustomerPage] = Query(LIST_CUSTOMERS_DEFINITION)
        self.list_customers_script.default(list_customers_listed_default())
        self.get_invoice_script: Query[GetInvoiceInput, InvoiceStatus] = Query(GET_INVOICE_DEFINITION)
        self.get_invoice_script.default(get_invoice_found_default())
        self.list_invoices_script: Query[ListInvoicesInput, InvoicePage] = Query(LIST_INVOICES_DEFINITION)
        self.list_invoices_script.default(list_invoices_listed_default())
        self.get_event_script: Query[GetEventInput, EventSummary] = Query(GET_EVENT_DEFINITION)
        self.get_event_script.default(get_event_found_default())
        self.list_events_script: Query[ListEventsInput, EventPage] = Query(LIST_EVENTS_DEFINITION)
        self.list_events_script.default(list_events_listed_default())
        self._connection = new_connection_with_operations(
            get_subscription=self.get_subscription_script,
            list_subscriptions=self.list_subscriptions_script,
            get_customer=self.get_customer_script,
            list_customers=self.list_customers_script,
            get_invoice=self.get_invoice_script,
            list_invoices=self.list_invoices_script,
            get_event=self.get_event_script,
            list_events=self.list_events_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.chargebee.chargebeemock")

__all__ = [
    "Mock",
    "get_subscription_found",
    "get_subscription_not_found",
    "get_subscription_provider_rejected",
    "get_subscription_invalid_response",
    "get_subscription_defect",
    "get_subscription_retry",
    "get_subscription_found_default",
    "list_subscriptions_listed",
    "list_subscriptions_provider_rejected",
    "list_subscriptions_invalid_response",
    "list_subscriptions_defect",
    "list_subscriptions_retry",
    "list_subscriptions_listed_default",
    "get_customer_found",
    "get_customer_not_found",
    "get_customer_provider_rejected",
    "get_customer_invalid_response",
    "get_customer_defect",
    "get_customer_retry",
    "get_customer_found_default",
    "list_customers_listed",
    "list_customers_provider_rejected",
    "list_customers_invalid_response",
    "list_customers_defect",
    "list_customers_retry",
    "list_customers_listed_default",
    "get_invoice_found",
    "get_invoice_not_found",
    "get_invoice_provider_rejected",
    "get_invoice_invalid_response",
    "get_invoice_defect",
    "get_invoice_retry",
    "get_invoice_found_default",
    "list_invoices_listed",
    "list_invoices_provider_rejected",
    "list_invoices_invalid_response",
    "list_invoices_defect",
    "list_invoices_retry",
    "list_invoices_listed_default",
    "get_event_found",
    "get_event_not_found",
    "get_event_provider_rejected",
    "get_event_invalid_response",
    "get_event_defect",
    "get_event_retry",
    "get_event_found_default",
    "list_events_listed",
    "list_events_provider_rejected",
    "list_events_invalid_response",
    "list_events_defect",
    "list_events_retry",
    "list_events_listed_default",
]
