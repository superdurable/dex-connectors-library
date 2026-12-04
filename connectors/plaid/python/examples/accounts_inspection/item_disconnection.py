# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Disconnect the linked Plaid Item."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.plaid import (
    Connection,
    ItemRemoval,
    RemoveItemInput,
    new_remove_item_step,
)

FLOW_TYPE = "PlaidItemDisconnectionPython"
CONNECTION_NAME = "plaid"
_CALL_STEP_TYPE = "CallPlaidRemoveItem"
_RESULT = dex.Attribute("plaid-item-disconnection", ItemRemoval)


@dataclass(frozen=True, slots=True)
class DisconnectItemRequest:
    """The static Plaid connection identifies the linked Item."""


def map_to_operation_input(request: DisconnectItemRequest) -> RemoveItemInput:
    """Use the Item bound to this connection."""
    return RemoveItemInput()


# dex:group group-id:plaid group-label:"Plaid"
# dex:explanation text:"Start the Plaid request."
class _StartRequest(dex.Step[DisconnectItemRequest]):
    def get_step_type(self) -> str:
        return "StartPlaidRemoveItem"

    def execute(self, context: dex.Context, input: DisconnectItemRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallPlaidRemoveItem"), input)


# dex:group group-id:plaid group-label:"Plaid"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteRequest(dex.Step[MutationResult[ItemRemoval]]):
    def get_step_type(self) -> str:
        return "CompletePlaidRemoveItem"

    def execute(self, context: dex.Context, input: MutationResult[ItemRemoval]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ItemDisconnectionFlow(dex.Flow[DisconnectItemRequest]):
    """Disconnect the linked Plaid Item through the static plaid connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("the Item Flow requires the static plaid connection")
        self._start = _StartRequest()
        self._complete = _CompleteRequest()
        self._call = new_remove_item_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=DisconnectItemRequest,
            annotations={
                "groupId": "plaid",
                "groupLabel": "Plaid",
                "explanation": "Disconnect the linked Plaid Item.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            removed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "PlaidItemDisconnectionPython"

    def get_steps(self) -> dex.StepList[DisconnectItemRequest]:
        """Register the start, provider Step, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
