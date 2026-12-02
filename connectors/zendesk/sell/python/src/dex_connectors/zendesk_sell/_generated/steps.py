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
from ..models import CreateLeadInput, CreateRecordInput, DeleteLeadInput, DeleteLeadOutput, DeleteRecordInput, DeleteRecordOutput, GetLeadInput, GetRecordInput, LeadMetadata, LeadsPage, ListLeadsInput, ListRecordsInput, RecordsPage, SellRecord, UpdateLeadInput, UpdateRecordInput

StepInput = TypeVar("StepInput")

def new_list_records_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListRecordsInput],
    listed: dex.StepTarget[QueryResult[RecordsPage]],
    provider_rejected: dex.StepTarget[QueryResult[RecordsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[RecordsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[RecordsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[RecordsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListRecordsInput, RecordsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Sell Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Sell Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Sell Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_records"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_records_step, '__module__', 'dex_connectors.zendesk_sell.steps')

def new_get_record_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetRecordInput],
    found: dex.StepTarget[QueryResult[SellRecord]],
    not_found: dex.StepTarget[QueryResult[SellRecord]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SellRecord]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SellRecord]] | None = None,
    defect: dex.StepTarget[QueryResult[SellRecord]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SellRecord]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetRecordInput, SellRecord]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Sell Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Sell Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Sell Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_record"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_record_step, '__module__', 'dex_connectors.zendesk_sell.steps')

def new_create_record_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateRecordInput],
    created: dex.StepTarget[MutationResult[SellRecord]],
    provider_rejected: dex.StepTarget[MutationResult[SellRecord]] | None = None,
    defect: dex.StepTarget[MutationResult[SellRecord]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SellRecord]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SellRecord]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateRecordInput, SellRecord]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Sell Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Sell Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Sell Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_record"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_record_step, '__module__', 'dex_connectors.zendesk_sell.steps')

def new_update_record_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateRecordInput],
    updated: dex.StepTarget[MutationResult[SellRecord]],
    not_found: dex.StepTarget[MutationResult[SellRecord]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SellRecord]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SellRecord]] | None = None,
    defect: dex.StepTarget[MutationResult[SellRecord]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SellRecord]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateRecordInput, SellRecord]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Sell Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Sell Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Sell Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_record"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_record_step, '__module__', 'dex_connectors.zendesk_sell.steps')

def new_delete_record_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteRecordInput],
    deleted: dex.StepTarget[MutationResult[DeleteRecordOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteRecordOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteRecordOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteRecordOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteRecordOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteRecordInput, DeleteRecordOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Sell Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Sell Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Sell Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_record"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_record_step, '__module__', 'dex_connectors.zendesk_sell.steps')

def new_create_lead_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateLeadInput],
    created: dex.StepTarget[MutationResult[LeadMetadata]],
    provider_rejected: dex.StepTarget[MutationResult[LeadMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[LeadMetadata]] | None = None,
    uncertain: dex.StepTarget[MutationResult[LeadMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[LeadMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateLeadInput, LeadMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Sell Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Sell Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Sell Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    if uncertain is not None:
        branches["uncertain"] = uncertain
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "create_lead"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_lead_step, '__module__', 'dex_connectors.zendesk_sell.steps')

def new_update_lead_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateLeadInput],
    updated: dex.StepTarget[MutationResult[LeadMetadata]],
    not_found: dex.StepTarget[MutationResult[LeadMetadata]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[LeadMetadata]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[LeadMetadata]] | None = None,
    defect: dex.StepTarget[MutationResult[LeadMetadata]] | None = None,
    result_attribute: dex.Attribute[MutationResult[LeadMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateLeadInput, LeadMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Sell Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Sell Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Sell Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_lead"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_lead_step, '__module__', 'dex_connectors.zendesk_sell.steps')

def new_delete_lead_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteLeadInput],
    deleted: dex.StepTarget[MutationResult[DeleteLeadOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteLeadOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteLeadOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteLeadOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteLeadOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteLeadInput, DeleteLeadOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Sell Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Sell Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Sell Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "delete_lead"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_lead_step, '__module__', 'dex_connectors.zendesk_sell.steps')

def new_list_leads_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListLeadsInput],
    listed: dex.StepTarget[QueryResult[LeadsPage]],
    provider_rejected: dex.StepTarget[QueryResult[LeadsPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[LeadsPage]] | None = None,
    defect: dex.StepTarget[QueryResult[LeadsPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[LeadsPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListLeadsInput, LeadsPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Sell Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Sell Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Sell Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_leads"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_leads_step, '__module__', 'dex_connectors.zendesk_sell.steps')

def new_get_lead_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetLeadInput],
    found: dex.StepTarget[QueryResult[LeadMetadata]],
    not_found: dex.StepTarget[QueryResult[LeadMetadata]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[LeadMetadata]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[LeadMetadata]] | None = None,
    defect: dex.StepTarget[QueryResult[LeadMetadata]] | None = None,
    result_attribute: dex.Attribute[QueryResult[LeadMetadata]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetLeadInput, LeadMetadata]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Zendesk Sell Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Zendesk Sell Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Zendesk Sell Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_lead"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_lead_step, '__module__', 'dex_connectors.zendesk_sell.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
