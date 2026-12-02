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
from ..models import CreateCustomerInput, CreateDiscountInput, CreatePriceInput, CreateProductInput, CreateTransactionInput, CustomerIDInput, CustomerPage, DiscountIDInput, DiscountPage, GetTransactionInput, ListCustomersInput, ListDiscountsInput, ListPricesInput, ListProductsInput, ListSubscriptionsInput, ListTransactionsInput, PaddleCustomer, PaddleDiscount, PaddlePrice, PaddleProduct, PaddleSubscription, PriceIDInput, PricePage, ProductIDInput, ProductPage, SetNextBillingDateInput, SubscriptionIDInput, SubscriptionPage, TransactionPage, TransactionStatus, UpdateCustomerInput, UpdateDiscountInput, UpdatePriceInput, UpdateProductInput, UpdateTransactionInput

StepInput = TypeVar("StepInput")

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
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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

setattr(new_list_customers_step, '__module__', 'dex_connectors.paddle.steps')

def new_get_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CustomerIDInput],
    found: dex.StepTarget[QueryResult[PaddleCustomer]],
    not_found: dex.StepTarget[QueryResult[PaddleCustomer]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PaddleCustomer]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PaddleCustomer]] | None = None,
    defect: dex.StepTarget[QueryResult[PaddleCustomer]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PaddleCustomer]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, CustomerIDInput, PaddleCustomer]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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

setattr(new_get_customer_step, '__module__', 'dex_connectors.paddle.steps')

def new_create_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateCustomerInput],
    created: dex.StepTarget[MutationResult[PaddleCustomer]],
    uncertain: dex.StepTarget[MutationResult[PaddleCustomer]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddleCustomer]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddleCustomer]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddleCustomer]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateCustomerInput, PaddleCustomer]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_customer_step, '__module__', 'dex_connectors.paddle.steps')

def new_update_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCustomerInput],
    updated: dex.StepTarget[MutationResult[PaddleCustomer]],
    not_found: dex.StepTarget[MutationResult[PaddleCustomer]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddleCustomer]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PaddleCustomer]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddleCustomer]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddleCustomer]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCustomerInput, PaddleCustomer]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_customer_step, '__module__', 'dex_connectors.paddle.steps')

def new_archive_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CustomerIDInput],
    archived: dex.StepTarget[MutationResult[PaddleCustomer]],
    not_found: dex.StepTarget[MutationResult[PaddleCustomer]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddleCustomer]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PaddleCustomer]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddleCustomer]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddleCustomer]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CustomerIDInput, PaddleCustomer]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "archived": archived,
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
            operation=_bound_operation(connection, "archive_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_archive_customer_step, '__module__', 'dex_connectors.paddle.steps')

def new_list_discounts_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListDiscountsInput],
    listed: dex.StepTarget[QueryResult[DiscountPage]],
    provider_rejected: dex.StepTarget[QueryResult[DiscountPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DiscountPage]] | None = None,
    defect: dex.StepTarget[QueryResult[DiscountPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DiscountPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListDiscountsInput, DiscountPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_discounts"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_discounts_step, '__module__', 'dex_connectors.paddle.steps')

def new_get_discount_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DiscountIDInput],
    found: dex.StepTarget[QueryResult[PaddleDiscount]],
    not_found: dex.StepTarget[QueryResult[PaddleDiscount]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PaddleDiscount]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PaddleDiscount]] | None = None,
    defect: dex.StepTarget[QueryResult[PaddleDiscount]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PaddleDiscount]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, DiscountIDInput, PaddleDiscount]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_discount"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_discount_step, '__module__', 'dex_connectors.paddle.steps')

def new_create_discount_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateDiscountInput],
    created: dex.StepTarget[MutationResult[PaddleDiscount]],
    uncertain: dex.StepTarget[MutationResult[PaddleDiscount]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddleDiscount]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddleDiscount]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddleDiscount]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateDiscountInput, PaddleDiscount]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_discount"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_discount_step, '__module__', 'dex_connectors.paddle.steps')

def new_update_discount_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateDiscountInput],
    updated: dex.StepTarget[MutationResult[PaddleDiscount]],
    not_found: dex.StepTarget[MutationResult[PaddleDiscount]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddleDiscount]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PaddleDiscount]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddleDiscount]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddleDiscount]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateDiscountInput, PaddleDiscount]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_discount"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_discount_step, '__module__', 'dex_connectors.paddle.steps')

def new_archive_discount_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DiscountIDInput],
    archived: dex.StepTarget[MutationResult[PaddleDiscount]],
    not_found: dex.StepTarget[MutationResult[PaddleDiscount]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddleDiscount]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PaddleDiscount]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddleDiscount]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddleDiscount]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DiscountIDInput, PaddleDiscount]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "archived": archived,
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
            operation=_bound_operation(connection, "archive_discount"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_archive_discount_step, '__module__', 'dex_connectors.paddle.steps')

def new_list_products_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListProductsInput],
    listed: dex.StepTarget[QueryResult[ProductPage]],
    provider_rejected: dex.StepTarget[QueryResult[ProductPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ProductPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ProductPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ProductPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListProductsInput, ProductPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_products"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_products_step, '__module__', 'dex_connectors.paddle.steps')

def new_get_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ProductIDInput],
    found: dex.StepTarget[QueryResult[PaddleProduct]],
    not_found: dex.StepTarget[QueryResult[PaddleProduct]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PaddleProduct]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PaddleProduct]] | None = None,
    defect: dex.StepTarget[QueryResult[PaddleProduct]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PaddleProduct]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ProductIDInput, PaddleProduct]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_product"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_product_step, '__module__', 'dex_connectors.paddle.steps')

def new_create_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateProductInput],
    created: dex.StepTarget[MutationResult[PaddleProduct]],
    uncertain: dex.StepTarget[MutationResult[PaddleProduct]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddleProduct]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddleProduct]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddleProduct]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateProductInput, PaddleProduct]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_product"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_product_step, '__module__', 'dex_connectors.paddle.steps')

def new_update_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateProductInput],
    updated: dex.StepTarget[MutationResult[PaddleProduct]],
    not_found: dex.StepTarget[MutationResult[PaddleProduct]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddleProduct]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PaddleProduct]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddleProduct]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddleProduct]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateProductInput, PaddleProduct]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_product"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_product_step, '__module__', 'dex_connectors.paddle.steps')

def new_archive_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ProductIDInput],
    archived: dex.StepTarget[MutationResult[PaddleProduct]],
    not_found: dex.StepTarget[MutationResult[PaddleProduct]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddleProduct]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PaddleProduct]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddleProduct]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddleProduct]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ProductIDInput, PaddleProduct]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "archived": archived,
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
            operation=_bound_operation(connection, "archive_product"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_archive_product_step, '__module__', 'dex_connectors.paddle.steps')

def new_list_prices_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPricesInput],
    listed: dex.StepTarget[QueryResult[PricePage]],
    provider_rejected: dex.StepTarget[QueryResult[PricePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PricePage]] | None = None,
    defect: dex.StepTarget[QueryResult[PricePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PricePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPricesInput, PricePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_prices"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_prices_step, '__module__', 'dex_connectors.paddle.steps')

def new_get_price_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PriceIDInput],
    found: dex.StepTarget[QueryResult[PaddlePrice]],
    not_found: dex.StepTarget[QueryResult[PaddlePrice]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PaddlePrice]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PaddlePrice]] | None = None,
    defect: dex.StepTarget[QueryResult[PaddlePrice]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PaddlePrice]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, PriceIDInput, PaddlePrice]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_price"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_price_step, '__module__', 'dex_connectors.paddle.steps')

def new_create_price_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreatePriceInput],
    created: dex.StepTarget[MutationResult[PaddlePrice]],
    uncertain: dex.StepTarget[MutationResult[PaddlePrice]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddlePrice]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddlePrice]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddlePrice]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreatePriceInput, PaddlePrice]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_price"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_price_step, '__module__', 'dex_connectors.paddle.steps')

def new_update_price_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdatePriceInput],
    updated: dex.StepTarget[MutationResult[PaddlePrice]],
    not_found: dex.StepTarget[MutationResult[PaddlePrice]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddlePrice]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PaddlePrice]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddlePrice]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddlePrice]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdatePriceInput, PaddlePrice]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_price"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_price_step, '__module__', 'dex_connectors.paddle.steps')

def new_archive_price_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PriceIDInput],
    archived: dex.StepTarget[MutationResult[PaddlePrice]],
    not_found: dex.StepTarget[MutationResult[PaddlePrice]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddlePrice]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PaddlePrice]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddlePrice]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddlePrice]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PriceIDInput, PaddlePrice]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "archived": archived,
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
            operation=_bound_operation(connection, "archive_price"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_archive_price_step, '__module__', 'dex_connectors.paddle.steps')

def new_list_transactions_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListTransactionsInput],
    listed: dex.StepTarget[QueryResult[TransactionPage]],
    provider_rejected: dex.StepTarget[QueryResult[TransactionPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TransactionPage]] | None = None,
    defect: dex.StepTarget[QueryResult[TransactionPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TransactionPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListTransactionsInput, TransactionPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_transactions"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_transactions_step, '__module__', 'dex_connectors.paddle.steps')

def new_create_transaction_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateTransactionInput],
    created: dex.StepTarget[MutationResult[TransactionStatus]],
    uncertain: dex.StepTarget[MutationResult[TransactionStatus]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TransactionStatus]] | None = None,
    defect: dex.StepTarget[MutationResult[TransactionStatus]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TransactionStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateTransactionInput, TransactionStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_transaction"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_transaction_step, '__module__', 'dex_connectors.paddle.steps')

def new_update_transaction_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateTransactionInput],
    updated: dex.StepTarget[MutationResult[TransactionStatus]],
    not_found: dex.StepTarget[MutationResult[TransactionStatus]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TransactionStatus]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TransactionStatus]] | None = None,
    defect: dex.StepTarget[MutationResult[TransactionStatus]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TransactionStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateTransactionInput, TransactionStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_transaction"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_transaction_step, '__module__', 'dex_connectors.paddle.steps')

def new_cancel_transaction_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTransactionInput],
    canceled: dex.StepTarget[MutationResult[TransactionStatus]],
    not_found: dex.StepTarget[MutationResult[TransactionStatus]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[TransactionStatus]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[TransactionStatus]] | None = None,
    defect: dex.StepTarget[MutationResult[TransactionStatus]] | None = None,
    result_attribute: dex.Attribute[MutationResult[TransactionStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, GetTransactionInput, TransactionStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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
            operation=_bound_operation(connection, "cancel_transaction"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_cancel_transaction_step, '__module__', 'dex_connectors.paddle.steps')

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
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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

setattr(new_list_subscriptions_step, '__module__', 'dex_connectors.paddle.steps')

def new_get_subscription_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SubscriptionIDInput],
    found: dex.StepTarget[QueryResult[PaddleSubscription]],
    not_found: dex.StepTarget[QueryResult[PaddleSubscription]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PaddleSubscription]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PaddleSubscription]] | None = None,
    defect: dex.StepTarget[QueryResult[PaddleSubscription]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PaddleSubscription]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SubscriptionIDInput, PaddleSubscription]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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

setattr(new_get_subscription_step, '__module__', 'dex_connectors.paddle.steps')

def new_set_next_billing_date_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SetNextBillingDateInput],
    updated: dex.StepTarget[MutationResult[PaddleSubscription]],
    not_found: dex.StepTarget[MutationResult[PaddleSubscription]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaddleSubscription]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PaddleSubscription]] | None = None,
    defect: dex.StepTarget[MutationResult[PaddleSubscription]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaddleSubscription]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SetNextBillingDateInput, PaddleSubscription]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "set_next_billing_date"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_set_next_billing_date_step, '__module__', 'dex_connectors.paddle.steps')

def new_get_transaction_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetTransactionInput],
    found: dex.StepTarget[QueryResult[TransactionStatus]],
    not_found: dex.StepTarget[QueryResult[TransactionStatus]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[TransactionStatus]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[TransactionStatus]] | None = None,
    defect: dex.StepTarget[QueryResult[TransactionStatus]] | None = None,
    result_attribute: dex.Attribute[QueryResult[TransactionStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetTransactionInput, TransactionStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Paddle Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Paddle Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Paddle Step annotations must be strings")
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

setattr(new_get_transaction_step, '__module__', 'dex_connectors.paddle.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
