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
from ..models import ApproveInvoiceInput, ArchiveProductInput, CreateCustomerInput, CreateInvoiceInput, CreateProductInput, CustomerPage, CustomerProfile, DeleteCustomerInput, DeleteInvoiceInput, DeletedCustomer, DeletedInvoice, GetCustomerInput, GetInvoiceInput, GetProductInput, InvoicePage, InvoiceProfile, ListCustomersInput, ListInvoicesInput, ListProductsInput, ProductPage, ProductProfile, SendInvoiceInput, SentInvoice, UpdateCustomerInput, UpdateInvoiceInput, UpdateProductInput

StepInput = TypeVar("StepInput")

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
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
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

setattr(new_get_customer_step, '__module__', 'dex_connectors.wave.steps')

def new_list_customers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListCustomersInput],
    listed: dex.StepTarget[QueryResult[CustomerPage]],
    not_found: dex.StepTarget[QueryResult[CustomerPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CustomerPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CustomerPage]] | None = None,
    defect: dex.StepTarget[QueryResult[CustomerPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CustomerPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListCustomersInput, CustomerPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_customers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_customers_step, '__module__', 'dex_connectors.wave.steps')

def new_create_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateCustomerInput],
    created: dex.StepTarget[MutationResult[CustomerProfile]],
    provider_rejected: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CustomerProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateCustomerInput, CustomerProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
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

setattr(new_create_customer_step, '__module__', 'dex_connectors.wave.steps')

def new_update_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateCustomerInput],
    updated: dex.StepTarget[MutationResult[CustomerProfile]],
    provider_rejected: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[CustomerProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CustomerProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateCustomerInput, CustomerProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_customer_step, '__module__', 'dex_connectors.wave.steps')

def new_delete_customer_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteCustomerInput],
    deleted: dex.StepTarget[MutationResult[DeletedCustomer]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedCustomer]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedCustomer]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedCustomer]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedCustomer]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteCustomerInput, DeletedCustomer]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_customer"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_customer_step, '__module__', 'dex_connectors.wave.steps')

def new_list_products_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListProductsInput],
    listed: dex.StepTarget[QueryResult[ProductPage]],
    not_found: dex.StepTarget[QueryResult[ProductPage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ProductPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ProductPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ProductPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ProductPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListProductsInput, ProductPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_products"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_products_step, '__module__', 'dex_connectors.wave.steps')

def new_get_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetProductInput],
    found: dex.StepTarget[QueryResult[ProductProfile]],
    not_found: dex.StepTarget[QueryResult[ProductProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ProductProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ProductProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[ProductProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ProductProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetProductInput, ProductProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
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

setattr(new_get_product_step, '__module__', 'dex_connectors.wave.steps')

def new_create_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateProductInput],
    created: dex.StepTarget[MutationResult[ProductProfile]],
    provider_rejected: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ProductProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateProductInput, ProductProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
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

setattr(new_create_product_step, '__module__', 'dex_connectors.wave.steps')

def new_update_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateProductInput],
    updated: dex.StepTarget[MutationResult[ProductProfile]],
    provider_rejected: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ProductProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateProductInput, ProductProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_product"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_product_step, '__module__', 'dex_connectors.wave.steps')

def new_archive_product_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ArchiveProductInput],
    archived: dex.StepTarget[MutationResult[ProductProfile]],
    provider_rejected: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[ProductProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ProductProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ArchiveProductInput, ProductProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "archived": archived,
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
            operation=_bound_operation(connection, "archive_product"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_archive_product_step, '__module__', 'dex_connectors.wave.steps')

def new_list_invoices_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListInvoicesInput],
    listed: dex.StepTarget[QueryResult[InvoicePage]],
    not_found: dex.StepTarget[QueryResult[InvoicePage]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InvoicePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InvoicePage]] | None = None,
    defect: dex.StepTarget[QueryResult[InvoicePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InvoicePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListInvoicesInput, InvoicePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_invoices"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_invoices_step, '__module__', 'dex_connectors.wave.steps')

def new_get_invoice_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetInvoiceInput],
    found: dex.StepTarget[QueryResult[InvoiceProfile]],
    not_found: dex.StepTarget[QueryResult[InvoiceProfile]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[InvoiceProfile]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[InvoiceProfile]] | None = None,
    defect: dex.StepTarget[QueryResult[InvoiceProfile]] | None = None,
    result_attribute: dex.Attribute[QueryResult[InvoiceProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetInvoiceInput, InvoiceProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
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

setattr(new_get_invoice_step, '__module__', 'dex_connectors.wave.steps')

def new_create_invoice_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateInvoiceInput],
    created: dex.StepTarget[MutationResult[InvoiceProfile]],
    provider_rejected: dex.StepTarget[MutationResult[InvoiceProfile]] | None = None,
    uncertain: dex.StepTarget[MutationResult[InvoiceProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[InvoiceProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InvoiceProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateInvoiceInput, InvoiceProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_invoice"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_invoice_step, '__module__', 'dex_connectors.wave.steps')

def new_update_invoice_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateInvoiceInput],
    updated: dex.StepTarget[MutationResult[InvoiceProfile]],
    provider_rejected: dex.StepTarget[MutationResult[InvoiceProfile]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[InvoiceProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[InvoiceProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InvoiceProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateInvoiceInput, InvoiceProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_invoice"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_invoice_step, '__module__', 'dex_connectors.wave.steps')

def new_approve_invoice_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ApproveInvoiceInput],
    approved: dex.StepTarget[MutationResult[InvoiceProfile]],
    provider_rejected: dex.StepTarget[MutationResult[InvoiceProfile]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[InvoiceProfile]] | None = None,
    defect: dex.StepTarget[MutationResult[InvoiceProfile]] | None = None,
    result_attribute: dex.Attribute[MutationResult[InvoiceProfile]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ApproveInvoiceInput, InvoiceProfile]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "approved": approved,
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
            operation=_bound_operation(connection, "approve_invoice"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_approve_invoice_step, '__module__', 'dex_connectors.wave.steps')

def new_delete_invoice_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteInvoiceInput],
    deleted: dex.StepTarget[MutationResult[DeletedInvoice]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedInvoice]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeletedInvoice]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedInvoice]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedInvoice]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteInvoiceInput, DeletedInvoice]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_invoice"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_invoice_step, '__module__', 'dex_connectors.wave.steps')

def new_send_invoice_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SendInvoiceInput],
    sent: dex.StepTarget[MutationResult[SentInvoice]],
    provider_rejected: dex.StepTarget[MutationResult[SentInvoice]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SentInvoice]] | None = None,
    defect: dex.StepTarget[MutationResult[SentInvoice]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SentInvoice]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, SendInvoiceInput, SentInvoice]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Wave Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Wave Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Wave Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "sent": sent,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "send_invoice"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_send_invoice_step, '__module__', 'dex_connectors.wave.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
