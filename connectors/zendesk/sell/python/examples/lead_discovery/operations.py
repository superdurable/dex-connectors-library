# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable ZendeskSell read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.zendesk_sell import (
    Connection,
    CreateLeadInput,
    CreateRecordInput,
    DeleteLeadInput,
    DeleteLeadOutput,
    DeleteRecordInput,
    DeleteRecordOutput,
    GetRecordInput,
    LeadMetadata,
    ListRecordsInput,
    RecordsPage,
    SellRecord,
    UpdateLeadInput,
    UpdateRecordInput,
    new_create_lead_step,
    new_create_record_step,
    new_delete_lead_step,
    new_delete_record_step,
    new_get_record_step,
    new_list_records_step,
    new_update_lead_step,
    new_update_record_step,
)

CONNECTION_NAME = "zendesk-sell"


# dex:group group-id:zendesk-sell group-label:"ZendeskSell"
# dex:explanation text:"Return the listed result."
class _ListRecordsCompleted(dex.Step[QueryResult[RecordsPage]]):
    def get_step_type(self) -> str:
        return "ZendeskSellListRecordsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[RecordsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListRecordsFlow(dex.Flow[ListRecordsInput]):
    """List a page of Sell contacts, deals, tasks, or notes."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListRecordsCompleted()
        self._operation = new_list_records_step(
            step_type="ZendeskSellListRecords",
            step_input_type=ListRecordsInput,
            annotations={
                "groupId": "zendesk-sell",
                "groupLabel": "ZendeskSell",
                "explanation": "List a page of Sell contacts, deals, tasks, or notes.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSellListRecordsPython"

    def get_steps(self) -> dex.StepList[ListRecordsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-sell group-label:"ZendeskSell"
# dex:explanation text:"Return the found result."
class _GetRecordCompleted(dex.Step[QueryResult[SellRecord]]):
    def get_step_type(self) -> str:
        return "ZendeskSellGetRecordCompleted"

    def execute(self, context: dex.Context, input: QueryResult[SellRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetRecordFlow(dex.Flow[GetRecordInput]):
    """Read a Sell contact, deal, task, or note."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetRecordCompleted()
        self._operation = new_get_record_step(
            step_type="ZendeskSellGetRecord",
            step_input_type=GetRecordInput,
            annotations={
                "groupId": "zendesk-sell",
                "groupLabel": "ZendeskSell",
                "explanation": "Read a Sell contact, deal, task, or note.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSellGetRecordPython"

    def get_steps(self) -> dex.StepList[GetRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-sell group-label:"ZendeskSell"
# dex:explanation text:"Return the created result."
class _CreateRecordCompleted(dex.Step[MutationResult[SellRecord]]):
    def get_step_type(self) -> str:
        return "ZendeskSellCreateRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SellRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateRecordFlow(dex.Flow[CreateRecordInput]):
    """Create a Sell contact, deal, task, or note."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateRecordCompleted()
        self._operation = new_create_record_step(
            step_type="ZendeskSellCreateRecord",
            step_input_type=CreateRecordInput,
            annotations={
                "groupId": "zendesk-sell",
                "groupLabel": "ZendeskSell",
                "explanation": "Create a Sell contact, deal, task, or note.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSellCreateRecordPython"

    def get_steps(self) -> dex.StepList[CreateRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-sell group-label:"ZendeskSell"
# dex:explanation text:"Return the updated result."
class _UpdateRecordCompleted(dex.Step[MutationResult[SellRecord]]):
    def get_step_type(self) -> str:
        return "ZendeskSellUpdateRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SellRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateRecordFlow(dex.Flow[UpdateRecordInput]):
    """Set fields on an existing Sell record."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateRecordCompleted()
        self._operation = new_update_record_step(
            step_type="ZendeskSellUpdateRecord",
            step_input_type=UpdateRecordInput,
            annotations={
                "groupId": "zendesk-sell",
                "groupLabel": "ZendeskSell",
                "explanation": "Set fields on an existing Sell record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSellUpdateRecordPython"

    def get_steps(self) -> dex.StepList[UpdateRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-sell group-label:"ZendeskSell"
# dex:explanation text:"Return the deleted result."
class _DeleteRecordCompleted(dex.Step[MutationResult[DeleteRecordOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSellDeleteRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteRecordOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteRecordFlow(dex.Flow[DeleteRecordInput]):
    """Delete an existing Sell record."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteRecordCompleted()
        self._operation = new_delete_record_step(
            step_type="ZendeskSellDeleteRecord",
            step_input_type=DeleteRecordInput,
            annotations={
                "groupId": "zendesk-sell",
                "groupLabel": "ZendeskSell",
                "explanation": "Delete an existing Sell record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSellDeleteRecordPython"

    def get_steps(self) -> dex.StepList[DeleteRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-sell group-label:"ZendeskSell"
# dex:explanation text:"Return the created result."
class _CreateLeadCompleted(dex.Step[MutationResult[LeadMetadata]]):
    def get_step_type(self) -> str:
        return "ZendeskSellCreateLeadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[LeadMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateLeadFlow(dex.Flow[CreateLeadInput]):
    """Create a Sell lead."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateLeadCompleted()
        self._operation = new_create_lead_step(
            step_type="ZendeskSellCreateLead",
            step_input_type=CreateLeadInput,
            annotations={
                "groupId": "zendesk-sell",
                "groupLabel": "ZendeskSell",
                "explanation": "Create a Sell lead.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSellCreateLeadPython"

    def get_steps(self) -> dex.StepList[CreateLeadInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-sell group-label:"ZendeskSell"
# dex:explanation text:"Return the updated result."
class _UpdateLeadCompleted(dex.Step[MutationResult[LeadMetadata]]):
    def get_step_type(self) -> str:
        return "ZendeskSellUpdateLeadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[LeadMetadata]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateLeadFlow(dex.Flow[UpdateLeadInput]):
    """Set fields on an existing Sell lead."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateLeadCompleted()
        self._operation = new_update_lead_step(
            step_type="ZendeskSellUpdateLead",
            step_input_type=UpdateLeadInput,
            annotations={
                "groupId": "zendesk-sell",
                "groupLabel": "ZendeskSell",
                "explanation": "Set fields on an existing Sell lead.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSellUpdateLeadPython"

    def get_steps(self) -> dex.StepList[UpdateLeadInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:zendesk-sell group-label:"ZendeskSell"
# dex:explanation text:"Return the deleted result."
class _DeleteLeadCompleted(dex.Step[MutationResult[DeleteLeadOutput]]):
    def get_step_type(self) -> str:
        return "ZendeskSellDeleteLeadCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeleteLeadOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteLeadFlow(dex.Flow[DeleteLeadInput]):
    """Delete an existing Sell lead."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteLeadCompleted()
        self._operation = new_delete_lead_step(
            step_type="ZendeskSellDeleteLead",
            step_input_type=DeleteLeadInput,
            annotations={
                "groupId": "zendesk-sell",
                "groupLabel": "ZendeskSell",
                "explanation": "Delete an existing Sell lead.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "ZendeskSellDeleteLeadPython"

    def get_steps(self) -> dex.StepList[DeleteLeadInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
