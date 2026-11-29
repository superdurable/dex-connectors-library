# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first event on a Chargebee page."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.chargebee import (
    Connection,
    EventPage,
    EventSummary,
    GetEventInput,
    ListEventsInput,
    new_get_event_step,
    new_list_events_step,
)

CONNECTION_NAME = "chargebee"


# dex:group group-id:chargebee group-label:"Chargebee"
# dex:explanation text:"Select the first event on the requested page."
class SelectEvent(dex.Step[QueryResult[EventPage]]):
    def get_step_type(self) -> str:
        return "SelectBillingEvent"

    def execute(self, context: dex.Context, input: QueryResult[EventPage]) -> dex.StepDecision:
        if not input.value.events:
            return dex.graceful_complete()
        return dex.go_to(dex.StepRef("ReadBillingEvent"), GetEventInput(input.value.events[0].id))


# dex:group group-id:chargebee group-label:"Chargebee"
# dex:explanation text:"Return the selected event metadata."
class ReturnEvent(dex.Step[QueryResult[EventSummary]]):
    def get_step_type(self) -> str:
        return "ReturnBillingEvent"

    def execute(self, context: dex.Context, input: QueryResult[EventSummary]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class InspectEventFlow(dex.Flow[ListEventsInput]):
    """Return the first listed event's current metadata; an empty page completes without a result."""

    def __init__(self, connection: Connection) -> None:
        self.select = SelectEvent()
        self.complete = ReturnEvent()
        self.page = new_list_events_step(
            step_type="ListBillingEvents",
            step_input_type=ListEventsInput,
            annotations={
                "groupId": "chargebee",
                "groupLabel": "Chargebee",
                "explanation": "Read the requested event page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: selection,
            listed=self.select,
        )
        self.read = new_get_event_step(
            step_type="ReadBillingEvent",
            step_input_type=GetEventInput,
            annotations={
                "groupId": "chargebee",
                "groupLabel": "Chargebee",
                "explanation": "Look up the event selected from the page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: selection,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        return "PythonChargebeeInspectEvent"

    def get_steps(self) -> dex.StepList[ListEventsInput]:
        return dex.StepList.start_step(self.page).other_steps(self.select, self.read, self.complete)
