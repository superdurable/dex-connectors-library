# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first meeting for a selected lead."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.close import (
    Connection,
    GetMeetingInput,
    ListMeetingsInput,
    MeetingActivity,
    MeetingPage,
    new_get_meeting_step,
    new_list_meetings_step,
)

CONNECTION_NAME = "close"


@dataclass(frozen=True, slots=True)
class MeetingPageSelection:
    """Select a lead and the offset and size of its meeting page."""

    lead_id: str = field(metadata={"dex_json_name": "leadId"})
    skip: int = 0
    limit: int = 0


@dataclass(frozen=True, slots=True)
class MeetingInspection:
    """The selected meeting, or an empty result when the page has no rows."""

    record: MeetingActivity | None = None


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Use the supplied lead ID and page window."
class _StartPage(dex.Step[MeetingPageSelection]):
    def get_step_type(self) -> str:
        return "StartMeetingPage"

    def execute(self, context: dex.Context, input: MeetingPageSelection) -> dex.StepDecision:
        return dex.go_to(
            dex.StepRef("ListMeetings"),
            ListMeetingsInput(lead_id=input.lead_id, skip=input.skip, limit=input.limit),
        )


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Read the first result when the page contains records."
class _SelectMeeting(dex.Step[QueryResult[MeetingPage]]):
    def get_step_type(self) -> str:
        return "SelectMeeting"

    def execute(self, context: dex.Context, input: QueryResult[MeetingPage]) -> dex.StepDecision:
        if not input.value.meetings:
            return dex.graceful_complete(MeetingInspection())
        return dex.go_to(dex.StepRef("GetMeeting"), GetMeetingInput(meeting_id=input.value.meetings[0].id))


# dex:group group-id:close group-label:"Close"
# dex:explanation text:"Complete with the metadata returned by the detail query."
class _ReturnMeeting(dex.Step[QueryResult[MeetingActivity]]):
    def get_step_type(self) -> str:
        return "ReturnMeeting"

    def execute(self, context: dex.Context, input: QueryResult[MeetingActivity]) -> dex.StepDecision:
        return dex.graceful_complete(MeetingInspection(input.value))


class MeetingInspectionFlow(dex.Flow[MeetingPageSelection]):
    """List meetings and inspect the first result in a separate retryable Step."""

    def __init__(self, connection: Connection) -> None:
        self.start = _StartPage()
        self.select = _SelectMeeting()
        self.complete = _ReturnMeeting()
        self.page = new_list_meetings_step(
            step_type="ListMeetings",
            step_input_type=ListMeetingsInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            listed=self.select,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Read the selected page of meetings.",
            },
        )
        self.detail = new_get_meeting_step(
            step_type="GetMeeting",
            step_input_type=GetMeetingInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            found=self.complete,
            annotations={
                "groupId": "close",
                "groupLabel": "Close",
                "explanation": "Look up the selected meeting by ID.",
            },
        )

    def get_flow_type(self) -> str:
        return "CloseMeetingInspectionPython"

    def get_steps(self) -> dex.StepList[MeetingPageSelection]:
        return dex.StepList.start_step(self.start).other_steps(
            self.page, self.select, self.detail, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
