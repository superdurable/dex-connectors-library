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
from ..models import CustomerProfile, DisputeProfile, DisputesPage, GetCustomerInput, GetDisputeInput, GetPaymentMethodInput, GetRefundInput, GetTransactionInput, PaymentMethodProfile, RefundProfile, SearchDisputesInput, SearchTransactionsInput, TransactionProfile, TransactionsPage

StepInput = TypeVar("StepInput")

def new_get_dispute_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetDisputeInput],
    found: dex.StepTarget[QueryResult[DisputeProfile]],
    not_found: dex.StepTarget[QueryResult[DisputeProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DisputeProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DisputeProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[DisputeProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DisputeProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetDisputeInput, DisputeProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_dispute"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_dispute_step, '__module__', 'dex_connectors.braintree.steps')

def new_search_disputes_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchDisputesInput],
    searched: dex.StepTarget[QueryResult[DisputesPage]],
    not_found: dex.StepTarget[QueryResult[DisputesPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DisputesPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DisputesPage]] | None = None,
    defect: dex.StepTarget[QueryResult[DisputesPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DisputesPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchDisputesInput, DisputesPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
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
            operation=_bound_operation(connection, "search_disputes"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_disputes_step, '__module__', 'dex_connectors.braintree.steps')

def new_search_transactions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SearchTransactionsInput],
    searched: dex.StepTarget[QueryResult[TransactionsPage]],
    not_found: dex.StepTarget[QueryResult[TransactionsPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TransactionsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TransactionsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TransactionsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TransactionsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SearchTransactionsInput, TransactionsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "searched": searched,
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
            operation=_bound_operation(connection, "search_transactions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_transactions_step, '__module__', 'dex_connectors.braintree.steps')

def new_get_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetCustomerInput],
    found: dex.StepTarget[QueryResult[CustomerProfile]],
    not_found: dex.StepTarget[QueryResult[CustomerProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CustomerProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CustomerProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[CustomerProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CustomerProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetCustomerInput, CustomerProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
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

setattr(new_get_customer_step, '__module__', 'dex_connectors.braintree.steps')

def new_get_payment_method_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPaymentMethodInput],
    found: dex.StepTarget[QueryResult[PaymentMethodProfile]],
    not_found: dex.StepTarget[QueryResult[PaymentMethodProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PaymentMethodProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PaymentMethodProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[PaymentMethodProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PaymentMethodProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPaymentMethodInput, PaymentMethodProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_payment_method"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_payment_method_step, '__module__', 'dex_connectors.braintree.steps')

def new_get_refund_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetRefundInput],
    found: dex.StepTarget[QueryResult[RefundProfile]],
    not_found: dex.StepTarget[QueryResult[RefundProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[RefundProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[RefundProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[RefundProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[RefundProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetRefundInput, RefundProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_refund"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_refund_step, '__module__', 'dex_connectors.braintree.steps')

def new_get_transaction_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTransactionInput],
    found: dex.StepTarget[QueryResult[TransactionProfile]],
    not_found: dex.StepTarget[QueryResult[TransactionProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TransactionProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TransactionProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[TransactionProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TransactionProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTransactionInput, TransactionProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Braintree Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Braintree Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Braintree Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_transaction"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_transaction_step, '__module__', 'dex_connectors.braintree.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
