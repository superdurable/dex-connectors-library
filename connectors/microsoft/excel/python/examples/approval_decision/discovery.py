# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Excel workbook discovery and worksheet creation Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.microsoft_excel import (
    Connection,
    CreateWorksheetInput,
    CreateWorksheetOutput,
    FindTableRowInput,
    FindTableRowOutput,
    ListTableColumnsInput,
    ListTableColumnsOutput,
    ListWorkbooksInput,
    ListWorkbooksOutput,
    ListWorksheetsInput,
    ListWorksheetsOutput,
    new_create_worksheet_step,
    new_find_table_row_step,
    new_list_table_columns_step,
    new_list_workbooks_step,
    new_list_worksheets_step,
)

CONNECTION_NAME = "approvals"


# dex:group group-id:excel-workbook group-label:"Excel workbook"
# dex:explanation text:"Return the listed result."
class _ListTableColumnsCompleted(dex.Step[QueryResult[ListTableColumnsOutput]]):
    def execute(self, context: dex.Context, input: QueryResult[ListTableColumnsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTableColumnsFlow(dex.Flow[ListTableColumnsInput]):
    """Read the ordered columns of one Excel table."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListTableColumnsCompleted()
        self._operation = new_list_table_columns_step(
            step_type="ExcelListTableColumns",
            step_input_type=ListTableColumnsInput,
            annotations={
                "groupId": "excel-workbook",
                "groupLabel": "Excel workbook",
                "explanation": "Read the ordered columns of one Excel table.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ExcelListTableColumnsPython"

    def get_steps(self) -> dex.StepList[ListTableColumnsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:excel-workbook group-label:"Excel workbook"
# dex:explanation text:"Return the found result."
class _FindTableRowCompleted(dex.Step[QueryResult[FindTableRowOutput]]):
    def execute(self, context: dex.Context, input: QueryResult[FindTableRowOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class FindTableRowFlow(dex.Flow[FindTableRowInput]):
    """Find the first row with the exact typed column value."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _FindTableRowCompleted()
        self._operation = new_find_table_row_step(
            step_type="ExcelFindTableRow",
            step_input_type=FindTableRowInput,
            annotations={
                "groupId": "excel-workbook",
                "groupLabel": "Excel workbook",
                "explanation": "Find the first row with the exact typed column value.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ExcelFindTableRowPython"

    def get_steps(self) -> dex.StepList[FindTableRowInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:excel-workbook group-label:"Excel workbook"
# dex:explanation text:"Return the listed result."
class _ListWorksheetsCompleted(dex.Step[QueryResult[ListWorksheetsOutput]]):
    def execute(self, context: dex.Context, input: QueryResult[ListWorksheetsOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListWorksheetsFlow(dex.Flow[ListWorksheetsInput]):
    """List the worksheets of one Excel workbook."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListWorksheetsCompleted()
        self._operation = new_list_worksheets_step(
            step_type="ExcelListWorksheets",
            step_input_type=ListWorksheetsInput,
            annotations={
                "groupId": "excel-workbook",
                "groupLabel": "Excel workbook",
                "explanation": "List the worksheets of one Excel workbook.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ExcelListWorksheetsPython"

    def get_steps(self) -> dex.StepList[ListWorksheetsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:excel-workbook group-label:"Excel workbook"
# dex:explanation text:"Return the listed result."
class _ListWorkbooksCompleted(dex.Step[QueryResult[ListWorkbooksOutput]]):
    def execute(self, context: dex.Context, input: QueryResult[ListWorkbooksOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListWorkbooksFlow(dex.Flow[ListWorkbooksInput]):
    """Search one page of Excel workbooks in a drive."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListWorkbooksCompleted()
        self._operation = new_list_workbooks_step(
            step_type="ExcelListWorkbooks",
            step_input_type=ListWorkbooksInput,
            annotations={
                "groupId": "excel-workbook",
                "groupLabel": "Excel workbook",
                "explanation": "Search one page of Excel workbooks in a drive.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ExcelListWorkbooksPython"

    def get_steps(self) -> dex.StepList[ListWorkbooksInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:excel-workbook group-label:"Excel workbook"
# dex:explanation text:"Return the created result."
class _CreateWorksheetCompleted(dex.Step[MutationResult[CreateWorksheetOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[CreateWorksheetOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateWorksheetFlow(dex.Flow[CreateWorksheetInput]):
    """Add a named worksheet with a durable send cap."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateWorksheetCompleted()
        self._operation = new_create_worksheet_step(
            step_type="ExcelCreateWorksheet",
            step_input_type=CreateWorksheetInput,
            annotations={
                "groupId": "excel-workbook",
                "groupLabel": "Excel workbook",
                "explanation": "Add a named worksheet with a durable send cap.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ExcelCreateWorksheetPython"

    def get_steps(self) -> dex.StepList[CreateWorksheetInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
