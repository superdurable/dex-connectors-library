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
from ..models import CardBrands, CreatePaymentLinkInput, CreatedPaymentLink, ExpirePaymentLinkInput, GetPaymentLinkInput, ListPaymentMethodsInput, LookupCardBrandsByBINInput, PaymentLinkStatus, PaymentMethodPage, PaymentModificationInput, PaymentModificationReceipt, PaymentReferenceModificationInput

StepInput = TypeVar("StepInput")

def new_get_payment_link_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetPaymentLinkInput],
    found: dex.StepTarget[QueryResult[PaymentLinkStatus]],
    not_found: dex.StepTarget[QueryResult[PaymentLinkStatus]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[PaymentLinkStatus]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PaymentLinkStatus]] | None = None,
    defect: dex.StepTarget[QueryResult[PaymentLinkStatus]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PaymentLinkStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetPaymentLinkInput, PaymentLinkStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adyen Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adyen Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adyen Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_payment_link"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_payment_link_step, '__module__', 'dex_connectors.adyen.steps')

def new_lookup_card_brands_by_bin_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], LookupCardBrandsByBINInput],
    found: dex.StepTarget[QueryResult[CardBrands]],
    provider_rejected: dex.StepTarget[QueryResult[CardBrands]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CardBrands]] | None = None,
    defect: dex.StepTarget[QueryResult[CardBrands]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CardBrands]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, LookupCardBrandsByBINInput, CardBrands]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adyen Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adyen Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adyen Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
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
            operation=_bound_operation(connection, "lookup_card_brands_by_bin"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_lookup_card_brands_by_bin_step, '__module__', 'dex_connectors.adyen.steps')

def new_capture_payment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PaymentModificationInput],
    received: dex.StepTarget[MutationResult[PaymentModificationReceipt]],
    provider_rejected: dex.StepTarget[MutationResult[PaymentModificationReceipt]] | None = None,
    defect: dex.StepTarget[MutationResult[PaymentModificationReceipt]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaymentModificationReceipt]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PaymentModificationInput, PaymentModificationReceipt]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adyen Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adyen Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adyen Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "received": received,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "capture_payment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_capture_payment_step, '__module__', 'dex_connectors.adyen.steps')

def new_cancel_payment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PaymentReferenceModificationInput],
    received: dex.StepTarget[MutationResult[PaymentModificationReceipt]],
    provider_rejected: dex.StepTarget[MutationResult[PaymentModificationReceipt]] | None = None,
    defect: dex.StepTarget[MutationResult[PaymentModificationReceipt]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaymentModificationReceipt]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PaymentReferenceModificationInput, PaymentModificationReceipt]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adyen Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adyen Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adyen Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "received": received,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "cancel_payment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_cancel_payment_step, '__module__', 'dex_connectors.adyen.steps')

def new_refund_payment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PaymentModificationInput],
    received: dex.StepTarget[MutationResult[PaymentModificationReceipt]],
    provider_rejected: dex.StepTarget[MutationResult[PaymentModificationReceipt]] | None = None,
    defect: dex.StepTarget[MutationResult[PaymentModificationReceipt]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaymentModificationReceipt]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PaymentModificationInput, PaymentModificationReceipt]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adyen Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adyen Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adyen Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "received": received,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "refund_payment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_refund_payment_step, '__module__', 'dex_connectors.adyen.steps')

def new_reverse_payment_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PaymentReferenceModificationInput],
    received: dex.StepTarget[MutationResult[PaymentModificationReceipt]],
    provider_rejected: dex.StepTarget[MutationResult[PaymentModificationReceipt]] | None = None,
    defect: dex.StepTarget[MutationResult[PaymentModificationReceipt]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaymentModificationReceipt]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PaymentReferenceModificationInput, PaymentModificationReceipt]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adyen Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adyen Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adyen Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "received": received,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "reverse_payment"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_reverse_payment_step, '__module__', 'dex_connectors.adyen.steps')

def new_update_authorised_amount_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], PaymentModificationInput],
    received: dex.StepTarget[MutationResult[PaymentModificationReceipt]],
    provider_rejected: dex.StepTarget[MutationResult[PaymentModificationReceipt]] | None = None,
    defect: dex.StepTarget[MutationResult[PaymentModificationReceipt]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaymentModificationReceipt]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, PaymentModificationInput, PaymentModificationReceipt]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adyen Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adyen Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adyen Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "received": received,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "update_authorised_amount"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_authorised_amount_step, '__module__', 'dex_connectors.adyen.steps')

def new_list_payment_methods_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListPaymentMethodsInput],
    listed: dex.StepTarget[QueryResult[PaymentMethodPage]],
    provider_rejected: dex.StepTarget[QueryResult[PaymentMethodPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[PaymentMethodPage]] | None = None,
    defect: dex.StepTarget[QueryResult[PaymentMethodPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[PaymentMethodPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListPaymentMethodsInput, PaymentMethodPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adyen Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adyen Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adyen Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_payment_methods"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_payment_methods_step, '__module__', 'dex_connectors.adyen.steps')

def new_create_payment_link_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreatePaymentLinkInput],
    created: dex.StepTarget[MutationResult[CreatedPaymentLink]],
    provider_rejected: dex.StepTarget[MutationResult[CreatedPaymentLink]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CreatedPaymentLink]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedPaymentLink]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedPaymentLink]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreatePaymentLinkInput, CreatedPaymentLink]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adyen Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adyen Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adyen Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_payment_link"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_payment_link_step, '__module__', 'dex_connectors.adyen.steps')

def new_expire_payment_link_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ExpirePaymentLinkInput],
    expired: dex.StepTarget[MutationResult[PaymentLinkStatus]],
    not_found: dex.StepTarget[MutationResult[PaymentLinkStatus]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[PaymentLinkStatus]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[PaymentLinkStatus]] | None = None,
    defect: dex.StepTarget[MutationResult[PaymentLinkStatus]] | None = None,
    result_attribute: dex.Attribute[MutationResult[PaymentLinkStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ExpirePaymentLinkInput, PaymentLinkStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adyen Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adyen Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adyen Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "expired": expired,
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
            operation=_bound_operation(connection, "expire_payment_link"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_expire_payment_link_step, '__module__', 'dex_connectors.adyen.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
