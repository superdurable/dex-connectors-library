# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create a schedule entry using the named Basecamp connection."""

import dex
from dex_connectors.sdk import MutationResult

import dex_connectors.basecamp as basecamp

CONNECTION_NAME = "basecamp"


# dex:group group-id:basecamp group-label:"Basecamp"
# dex:explanation text:"Return the result confirmed by Basecamp."
class _Complete(dex.Step[MutationResult[basecamp.ScheduleEntry]]):
    def get_step_type(self) -> str:
        return "ReturnCreateScheduleEntry"

    def execute(
        self, context: dex.Context, input: MutationResult[basecamp.ScheduleEntry]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateScheduleEntryFlow(dex.Flow[basecamp.CreateScheduleEntryInput]):
    """Create a schedule entry within the configured send cap."""

    def __init__(self, connection: basecamp.Connection) -> None:
        self.complete = _Complete()
        self.operation = basecamp.new_create_schedule_entry_step(
            step_type="CreateScheduleEntry",
            step_input_type=basecamp.CreateScheduleEntryInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Create a schedule entry in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=self.complete,
        )

    def get_flow_type(self) -> str:
        return "BasecampCreateScheduleEntryPython"

    def get_steps(self) -> dex.StepList[basecamp.CreateScheduleEntryInput]:
        return dex.StepList.start_step(self.operation).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
