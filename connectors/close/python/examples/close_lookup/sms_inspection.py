# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first SMS message for a selected lead."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.close import (
    Connection,
    GetSMSInput,
    ListSMSInput,
    SMSActivity,
    SMSPage,
    new_get_sms_step,
    new_list_sms_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class SMSPageSelection:
    """Select a lead and the offset and size of its SMS page."""

    lead_id: str = field(metadata={"dex_json_name": "leadId"})
    skip: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class SMSInspection:
    """The selected SMS message, or an empty result when the page has no rows."""

    record: SMSActivity | None = None


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Use the supplied lead ID and page window."
class _StartPage(dex.Step[SMSPageSelection]):
    def get_step_type(self) -> str:
        return "StartSMSPage"

    def execute(self, context: dex.Context, input: SMSPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListSMS"), ListSMSInput(lead_id=input.lead_id, skip=input.skip, limit=input.limit)
        )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectSMS(dex.Step[QueryResult[SMSPage]]):
    def get_step_type(self) -> str:
        return "SelectSMS"

    def execute(self, context: dex.Context, input: QueryResult[SMSPage]) -> dex.StepDecision:
        if not input.value.messages:
            return dex.graceful_complete(SMSInspection())
        return dex.go_to(dex.StepRef("GetSMS"), GetSMSInput(sms_id=input.value.messages[0].id))


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnSMS(dex.Step[QueryResult[SMSActivity]]):
    def get_step_type(self) -> str:
        return "ReturnSMS"

    def execute(self, context: dex.Context, input: QueryResult[SMSActivity]) -> dex.StepDecision:
        return dex.graceful_complete(SMSInspection(input.value))


class SMSInspectionFlow(dex.Flow[SMSPageSelection]):
    """List SMS messages and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectSMS()
        self.complete = _ReturnSMS()
        self.page = new_list_sms_step(
            step_type="ListSMS",
            step_input_type=ListSMSInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Read the selected page of SMS messages.",
            },
        )
        self.detail = new_get_sms_step(
            step_type="GetSMS",
            step_input_type=GetSMSInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Look up the selected SMS message by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "CloseSMSInspectionPython"

    def get_steps(self) -> dex.StepList[SMSPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
