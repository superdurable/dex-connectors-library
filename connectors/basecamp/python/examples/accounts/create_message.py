# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create a message using the named Basecamp connection."""

import dex
from dex_connectors.sdk import MutationResult

import dex_connectors.basecamp as basecamp

CONNECTION_NAME = "basecamp"


# dex:group group-id:basecamp group-label:"Basecamp"
# dex:explanation text:"Return the result confirmed by Basecamp."
class _Complete(dex.Step[MutationResult[basecamp.Message]]):
    def get_step_type(self) -> str:
        return "ReturnCreateMessage"

    def execute(self, context: dex.Context, input: MutationResult[basecamp.Message]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateMessageFlow(dex.Flow[basecamp.CreateMessageInput]):
    """Create a message within the configured send cap."""

    def __init__(self, connection: basecamp.Connection) -> None:
        self.complete = _Complete()
        self.operation = basecamp.new_create_message_step(
            step_type="CreateMessage",
            step_input_type=basecamp.CreateMessageInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Create a message in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=self.complete,
        )

    def get_flow_type(self) -> str:
        return "BasecampCreateMessagePython"

    def get_steps(self) -> dex.StepList[basecamp.CreateMessageInput]:
        return dex.StepList.start_step(self.operation).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
