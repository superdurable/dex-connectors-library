# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read the linked resources for one To Do task."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.microsoft_todo import (
    Connection,
    LinkedResourcesPage,
    ListLinkedResourcesInput,
    new_list_linked_resources_step,
)

FLOW_TYPE = "MicrosoftTodoListLinkedResourcesPython"
CONNECTION_NAME = "microsoft-todo"
_CALL_STEP_TYPE = "CallMicrosoftTodoListLinkedResources"
_RESULT = dex.Attribute("microsoft-todo-list-linked-resources", LinkedResourcesPage)


@dataclass(frozen=True)
class Request:
    """Graph IDs selected from the preceding To Do list or resource result."""

    list_id: str
    task_id: str


def map_to_operation_input(request: Request) -> ListLinkedResourcesInput:
    """Build the typed provider input from Graph IDs."""
    return ListLinkedResourcesInput(request.list_id, request.task_id)


# dex:group group-id:provider group-label:"Microsoft To Do"
# dex:explanation text:"Start the Microsoft To Do request."
class _StartRequest(dex.Step[Request]):
    def get_step_type(self) -> str:
        return "StartMicrosoftTodoListLinkedResources"

    def execute(self, context: dex.Context, input: Request) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallMicrosoftTodoListLinkedResources"), input)


# dex:group group-id:provider group-label:"Microsoft To Do"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[LinkedResourcesPage]]):
    def get_step_type(self) -> str:
        return "CompleteMicrosoftTodoListLinkedResources"

    def execute(self, context: dex.Context, input: QueryResult[LinkedResourcesPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListLinkedResourcesFlow(dex.Flow[Request]):
    """Read the linked resources for one To Do task."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("ListLinkedResources requires the static microsoft-todo connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_list_linked_resources_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=Request,
            annotations={
                "groupId": "provider",
                "groupLabel": "Microsoft To Do",
                "explanation": "Read the linked resources for one To Do task.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "MicrosoftTodoListLinkedResourcesPython"

    def get_steps(self) -> dex.StepList[Request]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
