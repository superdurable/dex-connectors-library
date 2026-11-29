# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get segment from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, GetSegmentInput, Segment, new_get_segment_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-segment group-label:"Resend"
# dex:explanation text:"Return the projected Segment."
class _CompleteGetSegment(dex.Step[QueryResult[Segment]]):
    def get_step_type(self) -> str:
        return "ReturnGetSegment"

    def execute(self, context: dex.Context, input: QueryResult[Segment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetSegmentFlow(dex.Flow[GetSegmentInput]):
    """Get segment from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetSegment()
        self._read = new_get_segment_step(
            step_type="GetSegment",
            step_input_type=GetSegmentInput,
            annotations={
                "groupId": "get-segment",
                "groupLabel": "Resend",
                "explanation": "Get segment from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetSegment"

    def get_steps(self) -> dex.StepList[GetSegmentInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
