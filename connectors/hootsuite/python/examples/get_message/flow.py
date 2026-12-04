# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Hootsuite message Flow using the getMessage Query."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.hootsuite import (
    Connection,
    GetMessageInput,
    OutboundMessage,
    new_get_message_step,
)

FLOW_TYPE = "HootsuiteGetMessagePython"
CONNECTION_NAME = "hootsuite"
_CALL_STEP_TYPE = "CallGetMessage"
_RESULT = dex.Attribute("hootsuite-python-get-message", OutboundMessage)


@dataclass(frozen=True)
class Request:
    """Select an outbound Hootsuite message."""

    id: str


def map_to_operation_input(request: Request) -> GetMessageInput:
    """Send the request unchanged."""
    return GetMessageInput(id=request.id)


# dex:group group-id:hootsuite group-label:"Hootsuite"
# dex:explanation text:"Start the Hootsuite request."
class _StartRequest(dex.Step[Request]):
    def get_step_type(self) -> str:
        return "StartGetMessage"

    def execute(self, context: dex.Context, input: Request) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetMessage"), input)


# dex:group group-id:hootsuite group-label:"Hootsuite"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[OutboundMessage]]):
    def get_step_type(self) -> str:
        return "CompleteGetMessage"

    def execute(self, context: dex.Context, input: QueryResult[OutboundMessage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetMessageFlow(dex.Flow[Request]):
    """Run one getMessage operation through the static hootsuite connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the message Flow requires the static hootsuite connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_get_message_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=Request,
            annotations={
                "groupId": "hootsuite",
                "groupLabel": "Hootsuite",
                "explanation": "Read one outbound message by its Hootsuite ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "HootsuiteGetMessagePython"

    def get_steps(self) -> dex.StepList[Request]:
        """Register the start, provider Step, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
