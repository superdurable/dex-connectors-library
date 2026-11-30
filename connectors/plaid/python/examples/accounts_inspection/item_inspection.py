# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read the linked Plaid Item and its enabled products."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.plaid import (
    Connection,
    GetItemInput,
    ItemSummary,
    new_get_item_step,
)

FLOW_TYPE = "PlaidItemInspectionPython"
CONNECTION_NAME = "plaid"
_CALL_STEP_TYPE = "CallPlaidGetItem"
_RESULT = dex.Attribute("plaid-item-inspection", ItemSummary)


@dataclass(frozen=True, slots=True)
class InspectItemRequest:
    """The static Plaid connection identifies the linked Item."""


def map_to_operation_input(request: InspectItemRequest) -> GetItemInput:
    """Use the Item bound to this connection."""
    return GetItemInput()


# dex:group group-id:plaid group-label:"Plaid"
# dex:explanation text:"Start the Plaid request."
class _StartRequest(dex.Step[InspectItemRequest]):
    def get_step_type(self) -> str:
        return "StartPlaidGetItem"

    def execute(self, context: dex.Context, input: InspectItemRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallPlaidGetItem"), input)


# dex:group group-id:plaid group-label:"Plaid"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[QueryResult[ItemSummary]]):
    def get_step_type(self) -> str:
        return "CompletePlaidGetItem"

    def execute(self, context: dex.Context, input: QueryResult[ItemSummary]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ItemInspectionFlow(dex.Flow[InspectItemRequest]):
    """Read the linked Plaid Item and its enabled products through the static plaid connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the Item Flow requires the static plaid connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_get_item_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=InspectItemRequest,
            annotations={
                "groupId": "plaid",
                "groupLabel": "Plaid",
                "explanation": "Read the linked Plaid Item and its enabled products.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "PlaidItemInspectionPython"

    def get_steps(self) -> dex.StepList[InspectItemRequest]:
        """Register the start, provider Step, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
