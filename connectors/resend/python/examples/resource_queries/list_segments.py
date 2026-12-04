# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List segments from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, ListSegmentsInput, SegmentPage, new_list_segments_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-segments group-label:"Resend"
# dex:explanation text:"Return the projected SegmentPage."
class _CompleteListSegments(dex.Step[QueryResult[SegmentPage]]):
    def get_step_type(self) -> str:
        return "ReturnListSegments"

    def execute(self, context: dex.Context, input: QueryResult[SegmentPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSegmentsFlow(dex.Flow[ListSegmentsInput]):
    """List segments from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListSegments()
        self._read = new_list_segments_step(
            step_type="ListSegments",
            step_input_type=ListSegmentsInput,
            annotations={
                "groupId": "list-segments",
                "groupLabel": "Resend",
                "explanation": "List segments from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListSegments"

    def get_steps(self) -> dex.StepList[ListSegmentsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
