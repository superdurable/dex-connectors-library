# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Hootsuite message Flow using the deleteMessage Mutation."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.hootsuite import (
    Connection,
    DeletedMessage,
    DeleteMessageInput,
    new_delete_message_step,
)

FLOW_TYPE = "HootsuiteDeleteMessagePython"
CONNECTION_NAME = "hootsuite"
_CALL_STEP_TYPE = "CallDeleteMessage"
_RESULT = dex.Attribute("hootsuite-python-delete-message", DeletedMessage)


@dataclass(frozen=True)
class Request:
    """Select an outbound Hootsuite message."""

    id: str


def map_to_operation_input(request: Request) -> DeleteMessageInput:
    """Send the request unchanged."""
    return DeleteMessageInput(id=request.id)


# dex:group group-id:hootsuite group-label:"Hootsuite"
# dex:explanation text:"Start the Hootsuite request."
class _StartRequest(dex.Step[Request]):
    def get_step_type(self) -> str:
        return "StartDeleteMessage"

    def execute(self, context: dex.Context, input: Request) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallDeleteMessage"), input)


# dex:group group-id:hootsuite group-label:"Hootsuite"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[MutationResult[DeletedMessage]]):
    def get_step_type(self) -> str:
        return "CompleteDeleteMessage"

    def execute(self, context: dex.Context, input: MutationResult[DeletedMessage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class DeleteMessageFlow(dex.Flow[Request]):
    """Run one deleteMessage operation through the static hootsuite connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the message Flow requires the static hootsuite connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_delete_message_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=Request,
            annotations={
                "groupId": "hootsuite",
                "groupLabel": "Hootsuite",
                "explanation": "Delete one outbound message by its Hootsuite ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "HootsuiteDeleteMessagePython"

    def get_steps(self) -> dex.StepList[Request]:
        """Register the start, provider Step, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
