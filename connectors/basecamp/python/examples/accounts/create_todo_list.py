# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create a to-do list using the named Basecamp connection."""

import dex
from dex_connectors.sdk import MutationResult

import dex_connectors.basecamp as basecamp

CONNECTION_NAME = "basecamp"


# dex:group group-id:basecamp group-label:"Basecamp"
# dex:explanation text:"Return the result confirmed by Basecamp."
class _Complete(dex.Step[MutationResult[basecamp.TodoList]]):
    def get_step_type(self) -> str:
        return "ReturnCreateTodoList"

    def execute(self, context: dex.Context, input: MutationResult[basecamp.TodoList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTodoListFlow(dex.Flow[basecamp.CreateTodoListInput]):
    """Create a to-do list within the configured send cap."""

    def __init__(self, connection: basecamp.Connection) -> None:
        self.complete = _Complete()
        self.operation = basecamp.new_create_todo_list_step(
            step_type="CreateTodoList",
            step_input_type=basecamp.CreateTodoListInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Create a to-do list in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=self.complete,
        )

    def get_flow_type(self) -> str:
        return "BasecampCreateTodoListPython"

    def get_steps(self) -> dex.StepList[basecamp.CreateTodoListInput]:
        return dex.StepList.start_step(self.operation).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
