# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create a project using the named Basecamp connection."""

import dex
from dex_connectors.sdk import MutationResult

import dex_connectors.basecamp as basecamp

CONNECTION_NAME = "basecamp"


# dex:group group-id:basecamp group-label:"Basecamp"
# dex:explanation text:"Return the result confirmed by Basecamp."
class _Complete(dex.Step[MutationResult[basecamp.Project]]):
    def get_step_type(self) -> str:
        return "ReturnCreateProject"

    def execute(self, context: dex.Context, input: MutationResult[basecamp.Project]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateProjectFlow(dex.Flow[basecamp.CreateProjectInput]):
    """Create a project within the configured send cap."""

    def __init__(self, connection: basecamp.Connection, *, max_sends: int | None = None) -> None:
        self.complete = _Complete()
        self.operation = basecamp.new_create_project_step(
            step_type="CreateProject",
            step_input_type=basecamp.CreateProjectInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Create a project in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=self.complete,
            max_sends_override=max_sends,
        )

    def get_flow_type(self) -> str:
        return "BasecampCreateProjectPython"

    def get_steps(self) -> dex.StepList[basecamp.CreateProjectInput]:
        return dex.StepList.start_step(self.operation).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
