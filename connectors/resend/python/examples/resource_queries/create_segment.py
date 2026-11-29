# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create segment in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    CreateSegmentInput,
    SegmentReference,
    new_create_segment_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-segment group-label:"Resend"
# dex:explanation text:"Return the projected SegmentReference."
class _CompleteCreateSegment(dex.Step[MutationResult[SegmentReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateSegment"

    def execute(self, context: dex.Context, input: MutationResult[SegmentReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateSegmentFlow(dex.Flow[CreateSegmentInput]):
    """Create segment in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateSegment()
        self._action = new_create_segment_step(
            step_type="CreateSegment",
            step_input_type=CreateSegmentInput,
            annotations={
                "groupId": "create-segment",
                "groupLabel": "Resend",
                "explanation": "Create segment in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateSegment"

    def get_steps(self) -> dex.StepList[CreateSegmentInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
