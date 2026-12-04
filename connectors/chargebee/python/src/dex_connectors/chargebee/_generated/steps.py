# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import CustomerIdentity, CustomerPage, EventPage, EventSummary, GetCustomerInput, GetEventInput, GetInvoiceInput, GetSubscriptionInput, InvoicePage, InvoiceStatus, ListCustomersInput, ListEventsInput, ListInvoicesInput, ListSubscriptionsInput, SubscriptionPage, SubscriptionStatus

StepInput = TypeVar("StepInput")

def new_get_subscription_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSubscriptionInput],
    found: dex.StepTarget[QueryResult[SubscriptionStatus]],
    not_found: dex.StepTarget[QueryResult[SubscriptionStatus]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SubscriptionStatus]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscriptionStatus]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscriptionStatus]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscriptionStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSubscriptionInput, SubscriptionStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Chargebee Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Chargebee Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Chargebee Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_subscription"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_subscription_step, '__module__', 'dex_connectors.chargebee.steps')

def new_list_subscriptions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSubscriptionsInput],
    listed: dex.StepTarget[QueryResult[SubscriptionPage]],
    provider_rejected: dex.StepTarget[QueryResult[SubscriptionPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SubscriptionPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SubscriptionPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SubscriptionPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSubscriptionsInput, SubscriptionPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Chargebee Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Chargebee Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Chargebee Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_subscriptions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_subscriptions_step, '__module__', 'dex_connectors.chargebee.steps')

def new_get_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCustomerInput],
    found: dex.StepTarget[QueryResult[CustomerIdentity]],
    not_found: dex.StepTarget[QueryResult[CustomerIdentity]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CustomerIdentity]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CustomerIdentity]] | None = None,
    defect: dex.StepTarget[QueryResult[CustomerIdentity]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CustomerIdentity]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCustomerInput, CustomerIdentity]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Chargebee Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Chargebee Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Chargebee Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_customer_step, '__module__', 'dex_connectors.chargebee.steps')

def new_list_customers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCustomersInput],
    listed: dex.StepTarget[QueryResult[CustomerPage]],
    provider_rejected: dex.StepTarget[QueryResult[CustomerPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CustomerPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CustomerPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CustomerPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCustomersInput, CustomerPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Chargebee Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Chargebee Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Chargebee Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_customers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_customers_step, '__module__', 'dex_connectors.chargebee.steps')

def new_get_invoice_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInvoiceInput],
    found: dex.StepTarget[QueryResult[InvoiceStatus]],
    not_found: dex.StepTarget[QueryResult[InvoiceStatus]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InvoiceStatus]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InvoiceStatus]] | None = None,
    defect: dex.StepTarget[QueryResult[InvoiceStatus]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InvoiceStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInvoiceInput, InvoiceStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Chargebee Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Chargebee Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Chargebee Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_invoice"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_invoice_step, '__module__', 'dex_connectors.chargebee.steps')

def new_list_invoices_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListInvoicesInput],
    listed: dex.StepTarget[QueryResult[InvoicePage]],
    provider_rejected: dex.StepTarget[QueryResult[InvoicePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InvoicePage]] | None = None,
    defect: dex.StepTarget[QueryResult[InvoicePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InvoicePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListInvoicesInput, InvoicePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Chargebee Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Chargebee Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Chargebee Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_invoices"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_invoices_step, '__module__', 'dex_connectors.chargebee.steps')

def new_get_event_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetEventInput],
    found: dex.StepTarget[QueryResult[EventSummary]],
    not_found: dex.StepTarget[QueryResult[EventSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[EventSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EventSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[EventSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EventSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetEventInput, EventSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Chargebee Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Chargebee Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Chargebee Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_event"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_event_step, '__module__', 'dex_connectors.chargebee.steps')

def new_list_events_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListEventsInput],
    listed: dex.StepTarget[QueryResult[EventPage]],
    provider_rejected: dex.StepTarget[QueryResult[EventPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[EventPage]] | None = None,
    defect: dex.StepTarget[QueryResult[EventPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[EventPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListEventsInput, EventPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Chargebee Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Chargebee Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Chargebee Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "list_events"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_events_step, '__module__', 'dex_connectors.chargebee.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
