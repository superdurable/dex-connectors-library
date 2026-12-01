# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one linked resource by its Graph IDs."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.microsoft_todo import (
    Connection,
    GetLinkedResourceInput,
    LinkedResource,
    new_get_linked_resource_step,
)

FLOW_TYPE = "MicrosoftTodoGetLinkedResourcePython"
CONNECTION_NAME = "microsoft-todo"
_CALL_STEP_TYPE = "CallMicrosoftTodoGetLinkedResource"
_RESULT = dex.Attribute("microsoft-todo-get-linked-resource", LinkedResource)


@dataclass(frozen=True)
class Request:
    """Graph IDs selected from the preceding To Do list or resource result."""

    list_id: str
    task_id: str
    resource_id: str


def map_to_operation_input(request: Request) -> GetLinkedResourceInput:
    """Build the typed provider input from Graph IDs."""
    return GetLinkedResourceInput(request.list_id, request.task_id, request.resource_id)


# dex:group group-id:provider group-label:"Microsoft To Do"
# dex:explanation text:"Start the Microsoft To Do request."
class _StartRequest(dex.Step[Request]):
    def get_step_type(self) -> str:
        return "StartMicrosoftTodoGetLinkedResource"

    def execute(self, context: dex.Context, input: Request) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallMicrosoftTodoGetLinkedResource"), input)


# dex:group group-id:provider group-label:"Microsoft To Do"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[LinkedResource]]):
    def get_step_type(self) -> str:
        return "CompleteMicrosoftTodoGetLinkedResource"

    def execute(self, context: dex.Context, input: QueryResult[LinkedResource]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetLinkedResourceFlow(dex.Flow[Request]):
    """Read one linked resource by its Graph IDs."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("GetLinkedResource requires the static microsoft-todo connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_get_linked_resource_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=Request,
            annotations={
                "groupId": "provider",
                "groupLabel": "Microsoft To Do",
                "explanation": "Read one linked resource by its Graph IDs.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            retrieved=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "MicrosoftTodoGetLinkedResourcePython"

    def get_steps(self) -> dex.StepList[Request]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
