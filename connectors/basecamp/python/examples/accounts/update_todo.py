# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replace a to-do using the named Basecamp connection."""

import dex
from dex_connectors.sdk import MutationResult

import dex_connectors.basecamp as basecamp

CONNECTION_NAME = "basecamp"


# dex:group group-id:basecamp group-label:"Basecamp"
# dex:explanation text:"Return the to-do confirmed by Basecamp."
class _Complete(dex.Step[MutationResult[basecamp.Todo]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateTodo"

    def execute(self, context: dex.Context, input: MutationResult[basecamp.Todo]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateTodoFlow(dex.Flow[basecamp.UpdateTodoInput]):
    """Replace the selected to-do with its complete editable state."""

    def __init__(self, connection: basecamp.Connection) -> None:
        self.complete = _Complete()
        self.update = basecamp.new_update_todo_step(
            step_type="UpdateTodo",
            step_input_type=basecamp.UpdateTodoInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Replace the selected to-do.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            updated=self.complete,
        )

    def get_flow_type(self) -> str:
        return "BasecampUpdateTodoPython"

    def get_steps(self) -> dex.StepList[basecamp.UpdateTodoInput]:
        return dex.StepList.start_step(self.update).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
