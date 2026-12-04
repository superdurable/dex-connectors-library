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
from ..models import AddColumnInput, AddRowInput, ColumnPage, ColumnSummary, CreateFolderInFolderInput, CreateFolderInWorkspaceInput, CreateSheetInFolderInput, CreateSheetInWorkspaceInput, CreateWorkspaceInput, DeleteColumnInput, DeleteColumnOutput, DeleteFolderInput, DeleteFolderOutput, DeleteRowInput, DeleteRowOutput, DeleteSheetInput, DeleteSheetOutput, DeleteWorkspaceInput, DeleteWorkspaceOutput, FolderSummary, GetColumnInput, GetFolderInput, GetRowInput, GetSheetInput, GetWorkspaceInput, ListColumnsInput, ListSheetsInput, ListWorkspacesInput, Sheet, SheetPage, SheetRow, SheetSummary, UpdateColumnInput, UpdateFolderInput, UpdateRowInput, UpdateSheetInput, UpdateWorkspaceInput, WorkspacePage, WorkspaceSummary

StepInput = TypeVar("StepInput")

def new_list_sheets_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListSheetsInput],
    listed: dex.StepTarget[QueryResult[SheetPage]],
    provider_rejected: dex.StepTarget[QueryResult[SheetPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SheetPage]] | None = None,
    defect: dex.StepTarget[QueryResult[SheetPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SheetPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListSheetsInput, SheetPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_sheets"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_sheets_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_get_sheet_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetSheetInput],
    found: dex.StepTarget[QueryResult[Sheet]],
    not_found: dex.StepTarget[QueryResult[Sheet]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[Sheet]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[Sheet]] | None = None,
    defect: dex.StepTarget[QueryResult[Sheet]] | None = None,
    result_attribute: dex.Attribute[QueryResult[Sheet]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetSheetInput, Sheet]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_sheet"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_sheet_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_get_row_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetRowInput],
    found: dex.StepTarget[QueryResult[SheetRow]],
    not_found: dex.StepTarget[QueryResult[SheetRow]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[SheetRow]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SheetRow]] | None = None,
    defect: dex.StepTarget[QueryResult[SheetRow]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SheetRow]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetRowInput, SheetRow]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_row"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_row_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_add_row_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AddRowInput],
    added: dex.StepTarget[MutationResult[SheetRow]],
    provider_rejected: dex.StepTarget[MutationResult[SheetRow]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SheetRow]] | None = None,
    defect: dex.StepTarget[MutationResult[SheetRow]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SheetRow]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, AddRowInput, SheetRow]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "added": added,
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
            operation=_bound_operation(connection, "add_row"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_add_row_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_update_row_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateRowInput],
    updated: dex.StepTarget[MutationResult[SheetRow]],
    not_found: dex.StepTarget[MutationResult[SheetRow]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SheetRow]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SheetRow]] | None = None,
    defect: dex.StepTarget[MutationResult[SheetRow]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SheetRow]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateRowInput, SheetRow]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_row"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_row_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_delete_row_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteRowInput],
    deleted: dex.StepTarget[MutationResult[DeleteRowOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteRowOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteRowOutput]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeleteRowOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteRowOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteRowOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteRowInput, DeleteRowOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_row"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_row_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_create_sheet_in_workspace_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSheetInWorkspaceInput],
    created: dex.StepTarget[MutationResult[SheetSummary]],
    provider_rejected: dex.StepTarget[MutationResult[SheetSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SheetSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[SheetSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SheetSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSheetInWorkspaceInput, SheetSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_sheet_in_workspace"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_sheet_in_workspace_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_create_sheet_in_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateSheetInFolderInput],
    created: dex.StepTarget[MutationResult[SheetSummary]],
    provider_rejected: dex.StepTarget[MutationResult[SheetSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[SheetSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[SheetSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SheetSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateSheetInFolderInput, SheetSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_sheet_in_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_sheet_in_folder_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_update_sheet_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateSheetInput],
    updated: dex.StepTarget[MutationResult[SheetSummary]],
    not_found: dex.StepTarget[MutationResult[SheetSummary]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[SheetSummary]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[SheetSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[SheetSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[SheetSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateSheetInput, SheetSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_sheet"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_sheet_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_delete_sheet_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteSheetInput],
    deleted: dex.StepTarget[MutationResult[DeleteSheetOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteSheetOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteSheetOutput]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeleteSheetOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteSheetOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteSheetOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteSheetInput, DeleteSheetOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_sheet"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_sheet_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_list_columns_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListColumnsInput],
    listed: dex.StepTarget[QueryResult[ColumnPage]],
    provider_rejected: dex.StepTarget[QueryResult[ColumnPage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ColumnPage]] | None = None,
    defect: dex.StepTarget[QueryResult[ColumnPage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ColumnPage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListColumnsInput, ColumnPage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_columns"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_columns_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_get_column_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetColumnInput],
    found: dex.StepTarget[QueryResult[ColumnSummary]],
    not_found: dex.StepTarget[QueryResult[ColumnSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[ColumnSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[ColumnSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[ColumnSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[ColumnSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetColumnInput, ColumnSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_column"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_column_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_add_column_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], AddColumnInput],
    added: dex.StepTarget[MutationResult[ColumnSummary]],
    provider_rejected: dex.StepTarget[MutationResult[ColumnSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[ColumnSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[ColumnSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ColumnSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, AddColumnInput, ColumnSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "added": added,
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
            operation=_bound_operation(connection, "add_column"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_add_column_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_update_column_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateColumnInput],
    updated: dex.StepTarget[MutationResult[ColumnSummary]],
    not_found: dex.StepTarget[MutationResult[ColumnSummary]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[ColumnSummary]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[ColumnSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[ColumnSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[ColumnSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateColumnInput, ColumnSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_column"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_column_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_delete_column_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteColumnInput],
    deleted: dex.StepTarget[MutationResult[DeleteColumnOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteColumnOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteColumnOutput]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeleteColumnOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteColumnOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteColumnOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteColumnInput, DeleteColumnOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_column"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_column_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_get_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetFolderInput],
    found: dex.StepTarget[QueryResult[FolderSummary]],
    not_found: dex.StepTarget[QueryResult[FolderSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[FolderSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[FolderSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[FolderSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[FolderSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetFolderInput, FolderSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_folder_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_create_folder_in_workspace_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateFolderInWorkspaceInput],
    created: dex.StepTarget[MutationResult[FolderSummary]],
    provider_rejected: dex.StepTarget[MutationResult[FolderSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[FolderSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[FolderSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[FolderSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateFolderInWorkspaceInput, FolderSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_folder_in_workspace"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_folder_in_workspace_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_create_folder_in_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateFolderInFolderInput],
    created: dex.StepTarget[MutationResult[FolderSummary]],
    provider_rejected: dex.StepTarget[MutationResult[FolderSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[FolderSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[FolderSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[FolderSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateFolderInFolderInput, FolderSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_folder_in_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_folder_in_folder_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_update_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateFolderInput],
    updated: dex.StepTarget[MutationResult[FolderSummary]],
    not_found: dex.StepTarget[MutationResult[FolderSummary]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[FolderSummary]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[FolderSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[FolderSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[FolderSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateFolderInput, FolderSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_folder_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_delete_folder_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteFolderInput],
    deleted: dex.StepTarget[MutationResult[DeleteFolderOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteFolderOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteFolderOutput]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeleteFolderOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteFolderOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteFolderOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteFolderInput, DeleteFolderOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_folder"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_folder_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_list_workspaces_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], ListWorkspacesInput],
    listed: dex.StepTarget[QueryResult[WorkspacePage]],
    provider_rejected: dex.StepTarget[QueryResult[WorkspacePage]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[WorkspacePage]] | None = None,
    defect: dex.StepTarget[QueryResult[WorkspacePage]] | None = None,
    result_attribute: dex.Attribute[QueryResult[WorkspacePage]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, ListWorkspacesInput, WorkspacePage]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "list_workspaces"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_list_workspaces_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_get_workspace_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], GetWorkspaceInput],
    found: dex.StepTarget[QueryResult[WorkspaceSummary]],
    not_found: dex.StepTarget[QueryResult[WorkspaceSummary]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[WorkspaceSummary]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[WorkspaceSummary]] | None = None,
    defect: dex.StepTarget[QueryResult[WorkspaceSummary]] | None = None,
    result_attribute: dex.Attribute[QueryResult[WorkspaceSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, GetWorkspaceInput, WorkspaceSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "get_workspace"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_workspace_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_create_workspace_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CreateWorkspaceInput],
    created: dex.StepTarget[MutationResult[WorkspaceSummary]],
    provider_rejected: dex.StepTarget[MutationResult[WorkspaceSummary]] | None = None,
    uncertain: dex.StepTarget[MutationResult[WorkspaceSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[WorkspaceSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[WorkspaceSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, CreateWorkspaceInput, WorkspaceSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "create_workspace"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
            max_sends_override=max_sends_override,
        )
    )

setattr(new_create_workspace_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_update_workspace_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], UpdateWorkspaceInput],
    updated: dex.StepTarget[MutationResult[WorkspaceSummary]],
    not_found: dex.StepTarget[MutationResult[WorkspaceSummary]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[WorkspaceSummary]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[WorkspaceSummary]] | None = None,
    defect: dex.StepTarget[MutationResult[WorkspaceSummary]] | None = None,
    result_attribute: dex.Attribute[MutationResult[WorkspaceSummary]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, UpdateWorkspaceInput, WorkspaceSummary]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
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
            operation=_bound_operation(connection, "update_workspace"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_update_workspace_step, '__module__', 'dex_connectors.smartsheet.steps')

def new_delete_workspace_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], DeleteWorkspaceInput],
    deleted: dex.StepTarget[MutationResult[DeleteWorkspaceOutput]],
    not_found: dex.StepTarget[MutationResult[DeleteWorkspaceOutput]] | None = None,
    provider_rejected: dex.StepTarget[MutationResult[DeleteWorkspaceOutput]] | None = None,
    invalid_response: dex.StepTarget[MutationResult[DeleteWorkspaceOutput]] | None = None,
    defect: dex.StepTarget[MutationResult[DeleteWorkspaceOutput]] | None = None,
    result_attribute: dex.Attribute[MutationResult[DeleteWorkspaceOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
    # Accepted for compatibility; ignored because the operation is safe to repeat.
    max_sends_override: int | None = None,
) -> MutationStep[StepInput, DeleteWorkspaceInput, DeleteWorkspaceOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Smartsheet Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Smartsheet Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Smartsheet Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "deleted": deleted,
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
            operation=_bound_operation(connection, "delete_workspace"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_delete_workspace_step, '__module__', 'dex_connectors.smartsheet.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
