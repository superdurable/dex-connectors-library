# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Pinterest page Flow using the getPin Query."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.pinterest import (
    Connection,
    GetPinInput,
    Pin,
    new_get_pin_step,
)

FLOW_TYPE = "PinterestGetPinPython"
CONNECTION_NAME = "pinterest"
_CALL_STEP_TYPE = "CallGetPin"
_RESULT = dex.Attribute("pinterest-python-get-pin", Pin)


@dataclass(frozen=True, slots=True)
class GetPinRequest:
    """Start input for the Pinterest GetPin Flow."""

    pin_id: str = field(default="", metadata={"dex_json_name": "pinId"})


def map_to_operation_input(request: GetPinRequest) -> GetPinInput:
    """Map the Flow input to the connector Query."""
    return GetPinInput(pin_id=request.pin_id)


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Start the Pinterest request."
class _StartRequest(dex.Step[GetPinRequest]):
    def get_step_type(self) -> str:
        return "StartGetPin"

    def execute(self, context: dex.Context, input: GetPinRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetPin"), input)


# dex:group group-id:pinterest group-label:"Pinterest"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[Pin]]):
    def get_step_type(self) -> str:
        return "CompleteGetPin"

    def execute(self, context: dex.Context, input: QueryResult[Pin]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetPinFlow(dex.Flow[GetPinRequest]):
    """Run one getPin read through the static pinterest connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the GetPin Flow requires the static pinterest connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_get_pin_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=GetPinRequest,
            annotations={
                "groupId": "pinterest",
                "groupLabel": "Pinterest",
                "explanation": "Call the Pinterest GetPin query.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "PinterestGetPinPython"

    def get_steps(self) -> dex.StepList[GetPinRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
