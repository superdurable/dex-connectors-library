# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Insightly read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.insightly import (
    Connection,
    CreateRecordInput,
    DeletedRecord,
    DeleteRecordInput,
    GetRecordInput,
    ListRecordsInput,
    Record,
    RecordsPage,
    SearchRecordsInput,
    UpdateRecordInput,
    new_create_record_step,
    new_delete_record_step,
    new_get_record_step,
    new_list_records_step,
    new_search_records_step,
    new_update_record_step,
)

CONNECTION_NAME = "insightly"


# dex:group group-id:insightly group-label:"Insightly"
# dex:explanation text:"Return the listed result."
class _ListRecordsCompleted(dex.Step[QueryResult[RecordsPage]]):
    def get_step_type(self) -> str:
        return "InsightlyListRecordsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[RecordsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListRecordsFlow(dex.Flow[ListRecordsInput]):
    """List one page of CRM records."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListRecordsCompleted()
        self._operation = new_list_records_step(
            step_type="InsightlyListRecords",
            step_input_type=ListRecordsInput,
            annotations={
                "groupId": "insightly",
                "groupLabel": "Insightly",
                "explanation": "List one page of CRM records.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "InsightlyListRecordsPython"

    def get_steps(self) -> dex.StepList[ListRecordsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:insightly group-label:"Insightly"
# dex:explanation text:"Return the found result."
class _GetRecordCompleted(dex.Step[QueryResult[Record]]):
    def get_step_type(self) -> str:
        return "InsightlyGetRecordCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Record]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetRecordFlow(dex.Flow[GetRecordInput]):
    """Read a CRM record by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetRecordCompleted()
        self._operation = new_get_record_step(
            step_type="InsightlyGetRecord",
            step_input_type=GetRecordInput,
            annotations={
                "groupId": "insightly",
                "groupLabel": "Insightly",
                "explanation": "Read a CRM record by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "InsightlyGetRecordPython"

    def get_steps(self) -> dex.StepList[GetRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:insightly group-label:"Insightly"
# dex:explanation text:"Return the searched result."
class _SearchRecordsCompleted(dex.Step[QueryResult[RecordsPage]]):
    def get_step_type(self) -> str:
        return "InsightlySearchRecordsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[RecordsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchRecordsFlow(dex.Flow[SearchRecordsInput]):
    """Search CRM records by exact field value."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchRecordsCompleted()
        self._operation = new_search_records_step(
            step_type="InsightlySearchRecords",
            step_input_type=SearchRecordsInput,
            annotations={
                "groupId": "insightly",
                "groupLabel": "Insightly",
                "explanation": "Search CRM records by exact field value.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            searched=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "InsightlySearchRecordsPython"

    def get_steps(self) -> dex.StepList[SearchRecordsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:insightly group-label:"Insightly"
# dex:explanation text:"Return the created result."
class _CreateRecordCompleted(dex.Step[MutationResult[Record]]):
    def get_step_type(self) -> str:
        return "InsightlyCreateRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Record]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateRecordFlow(dex.Flow[CreateRecordInput]):
    """Create a primary CRM record."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateRecordCompleted()
        self._operation = new_create_record_step(
            step_type="InsightlyCreateRecord",
            step_input_type=CreateRecordInput,
            annotations={
                "groupId": "insightly",
                "groupLabel": "Insightly",
                "explanation": "Create a primary CRM record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "InsightlyCreateRecordPython"

    def get_steps(self) -> dex.StepList[CreateRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:insightly group-label:"Insightly"
# dex:explanation text:"Return the updated result."
class _UpdateRecordCompleted(dex.Step[MutationResult[Record]]):
    def get_step_type(self) -> str:
        return "InsightlyUpdateRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Record]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateRecordFlow(dex.Flow[UpdateRecordInput]):
    """Update fields on a primary CRM record."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateRecordCompleted()
        self._operation = new_update_record_step(
            step_type="InsightlyUpdateRecord",
            step_input_type=UpdateRecordInput,
            annotations={
                "groupId": "insightly",
                "groupLabel": "Insightly",
                "explanation": "Update fields on a primary CRM record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "InsightlyUpdateRecordPython"

    def get_steps(self) -> dex.StepList[UpdateRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:insightly group-label:"Insightly"
# dex:explanation text:"Return the deleted result."
class _DeleteRecordCompleted(dex.Step[MutationResult[DeletedRecord]]):
    def get_step_type(self) -> str:
        return "InsightlyDeleteRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteRecordFlow(dex.Flow[DeleteRecordInput]):
    """Delete a primary CRM record."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteRecordCompleted()
        self._operation = new_delete_record_step(
            step_type="InsightlyDeleteRecord",
            step_input_type=DeleteRecordInput,
            annotations={
                "groupId": "insightly",
                "groupLabel": "Insightly",
                "explanation": "Delete a primary CRM record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "InsightlyDeleteRecordPython"

    def get_steps(self) -> dex.StepList[DeleteRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
