# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first call for a selected lead."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.close import (
    CallActivity,
    CallPage,
    Connection,
    GetCallInput,
    ListCallsInput,
    new_get_call_step,
    new_list_calls_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class CallPageSelection:
    """Select a lead and the offset and size of its call page."""

    lead_id: str = field(metadata={"dex_json_name": "leadId"})
    skip: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class CallInspection:
    """The selected call, or an empty result when the page has no rows."""

    record: CallActivity | None = None


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Use the supplied lead ID and page window."
class _StartPage(dex.Step[CallPageSelection]):
    def get_step_type(self) -> str:
        return "StartCallPage"

    def execute(self, context: dex.Context, input: CallPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListCalls"),
            ListCallsInput(lead_id=input.lead_id, skip=input.skip, limit=input.limit),
        )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectCall(dex.Step[QueryResult[CallPage]]):
    def get_step_type(self) -> str:
        return "SelectCall"

    def execute(self, context: dex.Context, input: QueryResult[CallPage]) -> dex.StepDecision:
        if not input.value.calls:
            return dex.graceful_complete(CallInspection())
        return dex.go_to(dex.StepRef("GetCall"), GetCallInput(call_id=input.value.calls[0].id))


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnCall(dex.Step[QueryResult[CallActivity]]):
    def get_step_type(self) -> str:
        return "ReturnCall"

    def execute(self, context: dex.Context, input: QueryResult[CallActivity]) -> dex.StepDecision:
        return dex.graceful_complete(CallInspection(input.value))


class CallInspectionFlow(dex.Flow[CallPageSelection]):
    """List calls and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectCall()
        self.complete = _ReturnCall()
        self.page = new_list_calls_step(
            step_type="ListCalls",
            step_input_type=ListCallsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Read the selected page of calls.",
            },
        )
        self.detail = new_get_call_step(
            step_type="GetCall",
            step_input_type=GetCallInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Look up the selected call by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "CloseCallInspectionPython"

    def get_steps(self) -> dex.StepList[CallPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
