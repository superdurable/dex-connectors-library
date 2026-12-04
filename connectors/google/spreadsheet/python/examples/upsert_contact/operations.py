# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable GoogleSheets read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.google_spreadsheet import (
    AppendRowInput,
    ClearedValues,
    ClearValuesInput,
    Connection,
    CreateSheetInput,
    CreateSpreadsheetInput,
    DeletedSheet,
    DeletedSpreadsheet,
    DeleteSheetInput,
    DeleteSpreadsheetInput,
    GetSpreadsheetInput,
    RowWriteResult,
    SpreadsheetInfo,
    SpreadsheetTab,
    UpdateRowInput,
    new_append_row_step,
    new_clear_values_step,
    new_create_sheet_step,
    new_create_spreadsheet_step,
    new_delete_sheet_step,
    new_delete_spreadsheet_step,
    new_get_spreadsheet_step,
    new_update_row_step,
)

CONNECTION_NAME = "google-sheets-contacts"


# dex:group group-id:google-sheets group-label:"Google Sheets"
# dex:explanation text:"Return the found result."
class _GetSpreadsheetCompleted(dex.Step[QueryResult[SpreadsheetInfo]]):
    def get_step_type(self) -> str:
        return "GoogleSheetsGetSpreadsheetCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SpreadsheetInfo]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSpreadsheetFlow(dex.Flow[GetSpreadsheetInput]):
    """Read the title and tab identities of a spreadsheet."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetSpreadsheetCompleted()
        self._operation = new_get_spreadsheet_step(
            step_type="GoogleSheetsGetSpreadsheet",
            step_input_type=GetSpreadsheetInput,
            annotations={
                "groupId": "google-sheets",
                "groupLabel": "Google Sheets",
                "explanation": "Read the title and tab identities of a spreadsheet.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleSheetsGetSpreadsheetPython"

    def get_steps(self) -> dex.StepList[GetSpreadsheetInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-sheets group-label:"Google Sheets"
# dex:explanation text:"Return the created result."
class _CreateSpreadsheetCompleted(dex.Step[MutationResult[SpreadsheetInfo]]):
    def get_step_type(self) -> str:
        return "GoogleSheetsCreateSpreadsheetCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SpreadsheetInfo]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSpreadsheetFlow(dex.Flow[CreateSpreadsheetInput]):
    """Create a spreadsheet with the supplied title."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSpreadsheetCompleted()
        self._operation = new_create_spreadsheet_step(
            step_type="GoogleSheetsCreateSpreadsheet",
            step_input_type=CreateSpreadsheetInput,
            annotations={
                "groupId": "google-sheets",
                "groupLabel": "Google Sheets",
                "explanation": "Create a spreadsheet with the supplied title.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleSheetsCreateSpreadsheetPython"

    def get_steps(self) -> dex.StepList[CreateSpreadsheetInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-sheets group-label:"Google Sheets"
# dex:explanation text:"Return the deleted result."
class _DeleteSpreadsheetCompleted(dex.Step[MutationResult[DeletedSpreadsheet]]):
    def get_step_type(self) -> str:
        return "GoogleSheetsDeleteSpreadsheetCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedSpreadsheet]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSpreadsheetFlow(dex.Flow[DeleteSpreadsheetInput]):
    """Delete an app-accessible spreadsheet."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSpreadsheetCompleted()
        self._operation = new_delete_spreadsheet_step(
            step_type="GoogleSheetsDeleteSpreadsheet",
            step_input_type=DeleteSpreadsheetInput,
            annotations={
                "groupId": "google-sheets",
                "groupLabel": "Google Sheets",
                "explanation": "Delete an app-accessible spreadsheet.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleSheetsDeleteSpreadsheetPython"

    def get_steps(self) -> dex.StepList[DeleteSpreadsheetInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-sheets group-label:"Google Sheets"
# dex:explanation text:"Return the created result."
class _CreateSheetCompleted(dex.Step[MutationResult[SpreadsheetTab]]):
    def get_step_type(self) -> str:
        return "GoogleSheetsCreateSheetCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SpreadsheetTab]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSheetFlow(dex.Flow[CreateSheetInput]):
    """Create a tab with a stable numeric identity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateSheetCompleted()
        self._operation = new_create_sheet_step(
            step_type="GoogleSheetsCreateSheet",
            step_input_type=CreateSheetInput,
            annotations={
                "groupId": "google-sheets",
                "groupLabel": "Google Sheets",
                "explanation": "Create a tab with a stable numeric identity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleSheetsCreateSheetPython"

    def get_steps(self) -> dex.StepList[CreateSheetInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-sheets group-label:"Google Sheets"
# dex:explanation text:"Return the deleted result."
class _DeleteSheetCompleted(dex.Step[MutationResult[DeletedSheet]]):
    def get_step_type(self) -> str:
        return "GoogleSheetsDeleteSheetCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedSheet]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSheetFlow(dex.Flow[DeleteSheetInput]):
    """Delete a tab by its stable numeric identity."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteSheetCompleted()
        self._operation = new_delete_sheet_step(
            step_type="GoogleSheetsDeleteSheet",
            step_input_type=DeleteSheetInput,
            annotations={
                "groupId": "google-sheets",
                "groupLabel": "Google Sheets",
                "explanation": "Delete a tab by its stable numeric identity.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleSheetsDeleteSheetPython"

    def get_steps(self) -> dex.StepList[DeleteSheetInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-sheets group-label:"Google Sheets"
# dex:explanation text:"Return the cleared result."
class _ClearValuesCompleted(dex.Step[MutationResult[ClearedValues]]):
    def get_step_type(self) -> str:
        return "GoogleSheetsClearValuesCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ClearedValues]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ClearValuesFlow(dex.Flow[ClearValuesInput]):
    """Clear the cell values in one spreadsheet range."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ClearValuesCompleted()
        self._operation = new_clear_values_step(
            step_type="GoogleSheetsClearValues",
            step_input_type=ClearValuesInput,
            annotations={
                "groupId": "google-sheets",
                "groupLabel": "Google Sheets",
                "explanation": "Clear the cell values in one spreadsheet range.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            cleared=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleSheetsClearValuesPython"

    def get_steps(self) -> dex.StepList[ClearValuesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-sheets group-label:"Google Sheets"
# dex:explanation text:"Return the appended result."
class _AppendRowCompleted(dex.Step[MutationResult[RowWriteResult]]):
    def get_step_type(self) -> str:
        return "GoogleSheetsAppendRowCompleted"

    def execute(self, context: dex.Context, input: MutationResult[RowWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AppendRowFlow(dex.Flow[AppendRowInput]):
    """Append a row of raw cell values."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AppendRowCompleted()
        self._operation = new_append_row_step(
            step_type="GoogleSheetsAppendRow",
            step_input_type=AppendRowInput,
            annotations={
                "groupId": "google-sheets",
                "groupLabel": "Google Sheets",
                "explanation": "Append a row of raw cell values.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            appended=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleSheetsAppendRowPython"

    def get_steps(self) -> dex.StepList[AppendRowInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:google-sheets group-label:"Google Sheets"
# dex:explanation text:"Return the updated result."
class _UpdateRowCompleted(dex.Step[MutationResult[RowWriteResult]]):
    def get_step_type(self) -> str:
        return "GoogleSheetsUpdateRowCompleted"

    def execute(self, context: dex.Context, input: MutationResult[RowWriteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateRowFlow(dex.Flow[UpdateRowInput]):
    """Replace cell values at a known row position."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateRowCompleted()
        self._operation = new_update_row_step(
            step_type="GoogleSheetsUpdateRow",
            step_input_type=UpdateRowInput,
            annotations={
                "groupId": "google-sheets",
                "groupLabel": "Google Sheets",
                "explanation": "Replace cell values at a known row position.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "GoogleSheetsUpdateRowPython"

    def get_steps(self) -> dex.StepList[UpdateRowInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
