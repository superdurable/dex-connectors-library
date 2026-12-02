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
from ..models import AppendRowInput, ClearValuesInput, ClearedValues, CreateSheetInput, CreateSpreadsheetInput, DeleteSheetInput, DeleteSpreadsheetInput, DeletedSheet, DeletedSpreadsheet, FindRowInput, FindRowOutput, GetSpreadsheetInput, GetValuesInput, GetValuesOutput, RowWriteResult, SpreadsheetInfo, SpreadsheetTab, UpdateRowInput, UpsertRowInput, UpsertRowOutput

StepInput = TypeVar("StepInput")

def new_get_values_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetValuesInput],
    read: dex.StepTarget[QueryResult[GetValuesOutput]],
    not_found: dex.StepTarget[QueryResult[GetValuesOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[GetValuesOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[GetValuesOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[GetValuesOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[GetValuesOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetValuesInput, GetValuesOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Sheets Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Sheets Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Sheets Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "read": read,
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
            operation=_bound_operation(connection, "get_values"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_values_step, '__module__', 'dex_connectors.google_spreadsheet.steps')

def new_find_row_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], FindRowInput],
    found: dex.StepTarget[QueryResult[FindRowOutput]],
    not_found: dex.StepTarget[QueryResult[FindRowOutput]] | None = None,
    conflict: dex.StepTarget[QueryResult[FindRowOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[FindRowOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FindRowOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[FindRowOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FindRowOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, FindRowInput, FindRowOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Sheets Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Sheets Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Sheets Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if conflict is not None:
        branches["conflict"] = conflict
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
            operation=_bound_operation(connection, "find_row"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_find_row_step, '__module__', 'dex_connectors.google_spreadsheet.steps')

def new_upsert_row_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpsertRowInput],
    upserted: dex.StepTarget[MutationResult[UpsertRowOutput]],
    conflict: dex.StepTarget[MutationResult[UpsertRowOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[UpsertRowOutput]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[UpsertRowOutput]] | None = None,
    uncertain: dex.StepTarget[MutationResult[UpsertRowOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[UpsertRowOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[UpsertRowOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpsertRowInput, UpsertRowOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Sheets Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Sheets Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Sheets Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "upserted": upserted,
    }
    if conflict is not None:
        branches["conflict"] = conflict
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "upsert_row"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_upsert_row_step, '__module__', 'dex_connectors.google_spreadsheet.steps')

def new_get_spreadsheet_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSpreadsheetInput],
    found: dex.StepTarget[QueryResult[SpreadsheetInfo]],
    not_found: dex.StepTarget[QueryResult[SpreadsheetInfo]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SpreadsheetInfo]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SpreadsheetInfo]] | None = None,
    defect: dex.StepTarget[QueryResult[SpreadsheetInfo]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SpreadsheetInfo]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSpreadsheetInput, SpreadsheetInfo]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Sheets Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Sheets Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Sheets Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_spreadsheet"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_spreadsheet_step, '__module__', 'dex_connectors.google_spreadsheet.steps')

def new_create_spreadsheet_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSpreadsheetInput],
    created: dex.StepTarget[MutationResult[SpreadsheetInfo]],
    provider_rejected: dex.StepTarget[MutationResult[SpreadsheetInfo]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SpreadsheetInfo]] | None = None,
    defect: dex.StepTarget[MutationResult[SpreadsheetInfo]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SpreadsheetInfo]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSpreadsheetInput, SpreadsheetInfo]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Sheets Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Sheets Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Sheets Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_spreadsheet"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_spreadsheet_step, '__module__', 'dex_connectors.google_spreadsheet.steps')

def new_delete_spreadsheet_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSpreadsheetInput],
    deleted: dex.StepTarget[MutationResult[DeletedSpreadsheet]],
    provider_rejected: dex.StepTarget[MutationResult[DeletedSpreadsheet]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedSpreadsheet]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedSpreadsheet]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSpreadsheetInput, DeletedSpreadsheet]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Sheets Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Sheets Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Sheets Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_spreadsheet"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_spreadsheet_step, '__module__', 'dex_connectors.google_spreadsheet.steps')

def new_create_sheet_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSheetInput],
    created: dex.StepTarget[MutationResult[SpreadsheetTab]],
    not_found: dex.StepTarget[MutationResult[SpreadsheetTab]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SpreadsheetTab]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SpreadsheetTab]] | None = None,
    defect: dex.StepTarget[MutationResult[SpreadsheetTab]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SpreadsheetTab]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSheetInput, SpreadsheetTab]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Sheets Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Sheets Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Sheets Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "created": created,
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
            operation=_bound_operation(connection, "create_sheet"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_create_sheet_step, '__module__', 'dex_connectors.google_spreadsheet.steps')

def new_delete_sheet_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSheetInput],
    deleted: dex.StepTarget[MutationResult[DeletedSheet]],
    not_found: dex.StepTarget[MutationResult[DeletedSheet]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeletedSheet]] | None = None,
    defect: dex.StepTarget[MutationResult[DeletedSheet]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeletedSheet]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSheetInput, DeletedSheet]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Sheets Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Sheets Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Sheets Step annotations must be strings")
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
            operation=_bound_operation(connection, "delete_sheet"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_sheet_step, '__module__', 'dex_connectors.google_spreadsheet.steps')

def new_clear_values_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ClearValuesInput],
    cleared: dex.StepTarget[MutationResult[ClearedValues]],
    not_found: dex.StepTarget[MutationResult[ClearedValues]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ClearedValues]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ClearedValues]] | None = None,
    defect: dex.StepTarget[MutationResult[ClearedValues]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ClearedValues]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, ClearValuesInput, ClearedValues]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Sheets Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Sheets Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Sheets Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "cleared": cleared,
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
            operation=_bound_operation(connection, "clear_values"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_clear_values_step, '__module__', 'dex_connectors.google_spreadsheet.steps')

def new_append_row_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AppendRowInput],
    appended: dex.StepTarget[MutationResult[RowWriteResult]],
    not_found: dex.StepTarget[MutationResult[RowWriteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[RowWriteResult]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[RowWriteResult]] | None = None,
    uncertain: dex.StepTarget[MutationResult[RowWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[RowWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[RowWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, AppendRowInput, RowWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Sheets Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Sheets Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Sheets Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "appended": appended,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if uncertain is not None:
        branches["uncertain"] = uncertain
    if defect is not None:
        branches["defect"] = defect
    return MutationStep(
        MutationStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "append_row"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_append_row_step, '__module__', 'dex_connectors.google_spreadsheet.steps')

def new_update_row_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateRowInput],
    updated: dex.StepTarget[MutationResult[RowWriteResult]],
    not_found: dex.StepTarget[MutationResult[RowWriteResult]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[RowWriteResult]] | None = None,
    defect: dex.StepTarget[MutationResult[RowWriteResult]] | None = None,
    result_attribute: dex.Attribute[MutationResult[RowWriteResult]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateRowInput, RowWriteResult]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Google Sheets Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Google Sheets Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Google Sheets Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "updated": updated,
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
            operation=_bound_operation(connection, "update_row"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_row_step, '__module__', 'dex_connectors.google_spreadsheet.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
