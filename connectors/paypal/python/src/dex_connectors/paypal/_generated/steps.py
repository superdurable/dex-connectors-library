# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    MutationResult,
    MutationStep,
    MutationStepConfig,
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import CancelPayoutItemInput, CreatePayoutBatchInput, GetOrderInput, GetPayoutBatchInput, GetPayoutItemInput, ListTransactionsInput, Order, PayoutBatch, PayoutItem, TransactionPage

StepInput = TypeVar("StepInput")

def new_list_transactions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTransactionsInput],
    listed: dex.StepTarget[QueryResult[TransactionPage]],
    not_found: dex.StepTarget[QueryResult[TransactionPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TransactionPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TransactionPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TransactionPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TransactionPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTransactionsInput, TransactionPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PayPal Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PayPal Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PayPal Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "listed": listed,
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
            operation=_bound_operation(connection, "list_transactions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_transactions_step, '__module__', 'dex_connectors.paypal.steps')

def new_get_order_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetOrderInput],
    found: dex.StepTarget[QueryResult[Order]],
    not_found: dex.StepTarget[QueryResult[Order]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Order]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Order]] | None = None,
    defect: dex.StepTarget[QueryResult[Order]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Order]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetOrderInput, Order]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PayPal Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PayPal Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PayPal Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_order"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_order_step, '__module__', 'dex_connectors.paypal.steps')

def new_get_payout_batch_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPayoutBatchInput],
    found: dex.StepTarget[QueryResult[PayoutBatch]],
    not_found: dex.StepTarget[QueryResult[PayoutBatch]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PayoutBatch]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PayoutBatch]] | None = None,
    defect: dex.StepTarget[QueryResult[PayoutBatch]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PayoutBatch]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPayoutBatchInput, PayoutBatch]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PayPal Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PayPal Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PayPal Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_payout_batch"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_payout_batch_step, '__module__', 'dex_connectors.paypal.steps')

def new_get_payout_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPayoutItemInput],
    found: dex.StepTarget[QueryResult[PayoutItem]],
    not_found: dex.StepTarget[QueryResult[PayoutItem]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PayoutItem]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PayoutItem]] | None = None,
    defect: dex.StepTarget[QueryResult[PayoutItem]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PayoutItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPayoutItemInput, PayoutItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PayPal Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PayPal Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PayPal Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_payout_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_payout_item_step, '__module__', 'dex_connectors.paypal.steps')

def new_create_payout_batch_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreatePayoutBatchInput],
    created: dex.StepTarget[MutationResult[PayoutBatch]],
    provider_rejected: dex.StepTarget[MutationResult[PayoutBatch]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PayoutBatch]] | None = None,
    defect: dex.StepTarget[MutationResult[PayoutBatch]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PayoutBatch]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreatePayoutBatchInput, PayoutBatch]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PayPal Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PayPal Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PayPal Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_payout_batch"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_payout_batch_step, '__module__', 'dex_connectors.paypal.steps')

def new_cancel_payout_item_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CancelPayoutItemInput],
    canceled: dex.StepTarget[MutationResult[PayoutItem]],
    not_found: dex.StepTarget[MutationResult[PayoutItem]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PayoutItem]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PayoutItem]] | None = None,
    defect: dex.StepTarget[MutationResult[PayoutItem]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PayoutItem]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CancelPayoutItemInput, PayoutItem]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("PayPal Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("PayPal Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("PayPal Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "canceled": canceled,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "cancel_payout_item"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_cancel_payout_item_step, '__module__', 'dex_connectors.paypal.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
