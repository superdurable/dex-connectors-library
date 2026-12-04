# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Record one server-side event for a Heap user."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.heap import Connection, EventTracked, TrackEventInput, new_track_event_step

CONNECTION_NAME = "heap"


# dex:group group-id:heap group-label:"Heap"
# dex:explanation text:"Return Heap's acceptance result to the caller."
class _Complete(dex.Step[MutationResult[EventTracked]]):
    def get_step_type(self) -> str:
        return "CompleteHeapEventPython"

    def execute(self, context: dex.Context, input: MutationResult[EventTracked]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class EventFlow(dex.Flow[TrackEventInput]):
    """Record one server-side event for a Heap user."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _Complete()
        self._operation = new_track_event_step(
            step_type="TrackEventInHeap",
            step_input_type=TrackEventInput,
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            annotations={
                "groupId": "heap",
                "groupLabel": "Heap",
                "explanation": "Record one server-side event for a Heap user.",
            },
            tracked=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered Flow identity."""
        return "HeapEventPython"

    def get_steps(self) -> dex.StepList[TrackEventInput]:
        """Register the Heap mutation and its completion Step."""
        return dex.StepList.start_step(self._operation).other_steps(self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """The caller receives the result at completion."""
        return dex.PersistenceSchema.of()
