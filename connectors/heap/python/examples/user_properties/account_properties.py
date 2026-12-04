# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Set absolute properties for one Heap account."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.heap import (
    AccountPropertiesResult,
    Connection,
    SetAccountPropertiesInput,
    new_set_account_properties_step,
)

CONNECTION_NAME = "heap"


# dex:group group-id:heap group-label:"Heap"
# dex:explanation text:"Return Heap's acceptance result to the caller."
class _Complete(dex.Step[MutationResult[AccountPropertiesResult]]):
    def get_step_type(self) -> str:
        return "CompleteHeapAccountPropertiesPython"

    def execute(
        self, context: dex.Context, input: MutationResult[AccountPropertiesResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AccountPropertiesFlow(dex.Flow[SetAccountPropertiesInput]):
    """Set absolute properties for one Heap account."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _Complete()
        self._operation = new_set_account_properties_step(
            step_type="SetAccountPropertiesInHeap",
            step_input_type=SetAccountPropertiesInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            annotations={
                "groupId": "heap",
                "groupLabel": "Heap",
                "explanation": "Set absolute properties for one Heap account.",
            },
            accepted=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered Flow identity."""
        return "HeapAccountPropertiesPython"

    def get_steps(self) -> dex.StepList[SetAccountPropertiesInput]:
        """Register the Heap mutation and its completion Step."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """The caller receives the result at completion."""
        return dex.PersistenceSchema.of()
