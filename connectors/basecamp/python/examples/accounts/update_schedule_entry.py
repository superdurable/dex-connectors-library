# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replace a schedule entry using the named Basecamp connection."""

import dex
from dex_connectors.sdk import MutationResult

import dex_connectors.basecamp as basecamp

CONNECTION_NAME = "basecamp"


# dex:group group-id:basecamp group-label:"Basecamp"
# dex:explanation text:"Return the schedule entry confirmed by Basecamp."
class _Complete(dex.Step[MutationResult[basecamp.ScheduleEntry]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateScheduleEntry"

    def execute(
        self, context: dex.Context, input: MutationResult[basecamp.ScheduleEntry]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateScheduleEntryFlow(dex.Flow[basecamp.UpdateScheduleEntryInput]):
    """Replace the selected schedule entry with its complete editable state."""

    def __init__(self, connection: basecamp.Connection) -> None:
        self.complete = _Complete()
        self.update = basecamp.new_update_schedule_entry_step(
            step_type="UpdateScheduleEntry",
            step_input_type=basecamp.UpdateScheduleEntryInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Replace the selected schedule entry.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=self.complete,
        )

    def get_flow_type(self) -> str:
        return "BasecampUpdateScheduleEntryPython"

    def get_steps(self) -> dex.StepList[basecamp.UpdateScheduleEntryInput]:
        return dex.StepList.start_step(self.update).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
