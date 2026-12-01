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
from ..models import AgreementPage, AgreementStatus, AgreementVisibility, CancelAgreementInput, CancelledAgreement, CreateAgreementReminderInput, CreatedAgreementReminder, GetAgreementInput, ListAgreementsInput, UpdateAgreementVisibilityInput

StepInput = TypeVar("StepInput")

def new_cancel_agreement_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CancelAgreementInput],
    cancelled: dex.StepTarget[MutationResult[CancelledAgreement]],
    not_found: dex.StepTarget[MutationResult[CancelledAgreement]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[CancelledAgreement]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[CancelledAgreement]] | None = None,
    defect: dex.StepTarget[MutationResult[CancelledAgreement]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CancelledAgreement]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CancelAgreementInput, CancelledAgreement]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Acrobat Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Acrobat Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Acrobat Sign Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "cancelled": cancelled,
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
            operation=_bound_operation(connection, "cancel_agreement"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_cancel_agreement_step, '__module__', 'dex_connectors.adobe_acrobat_sign.steps')

def new_create_agreement_reminder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateAgreementReminderInput],
    created: dex.StepTarget[MutationResult[CreatedAgreementReminder]],
    provider_rejected: dex.StepTarget[MutationResult[CreatedAgreementReminder]] | None = None,
    uncertain: dex.StepTarget[MutationResult[CreatedAgreementReminder]] | None = None,
    defect: dex.StepTarget[MutationResult[CreatedAgreementReminder]] | None = None,
    result_attribute: dex.Attribute[MutationResult[CreatedAgreementReminder]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateAgreementReminderInput, CreatedAgreementReminder]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Acrobat Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Acrobat Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Acrobat Sign Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_agreement_reminder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_agreement_reminder_step, '__module__', 'dex_connectors.adobe_acrobat_sign.steps')

def new_get_agreement_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetAgreementInput],
    found: dex.StepTarget[QueryResult[AgreementStatus]],
    not_found: dex.StepTarget[QueryResult[AgreementStatus]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[AgreementStatus]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AgreementStatus]] | None = None,
    defect: dex.StepTarget[QueryResult[AgreementStatus]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AgreementStatus]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetAgreementInput, AgreementStatus]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Acrobat Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Acrobat Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Acrobat Sign Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_agreement"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_agreement_step, '__module__', 'dex_connectors.adobe_acrobat_sign.steps')

def new_list_agreements_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListAgreementsInput],
    listed: dex.StepTarget[QueryResult[AgreementPage]],
    provider_rejected: dex.StepTarget[QueryResult[AgreementPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[AgreementPage]] | None = None,
    defect: dex.StepTarget[QueryResult[AgreementPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[AgreementPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListAgreementsInput, AgreementPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Acrobat Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Acrobat Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Acrobat Sign Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_agreements"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_agreements_step, '__module__', 'dex_connectors.adobe_acrobat_sign.steps')

def new_update_agreement_visibility_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateAgreementVisibilityInput],
    updated: dex.StepTarget[MutationResult[AgreementVisibility]],
    not_found: dex.StepTarget[MutationResult[AgreementVisibility]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[AgreementVisibility]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[AgreementVisibility]] | None = None,
    defect: dex.StepTarget[MutationResult[AgreementVisibility]] | None = None,
    result_attribute: dex.Attribute[MutationResult[AgreementVisibility]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateAgreementVisibilityInput, AgreementVisibility]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Adobe Acrobat Sign Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Adobe Acrobat Sign Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Adobe Acrobat Sign Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_agreement_visibility"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_agreement_visibility_step, '__module__', 'dex_connectors.adobe_acrobat_sign.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
