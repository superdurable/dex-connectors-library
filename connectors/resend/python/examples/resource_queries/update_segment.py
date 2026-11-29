# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update segment in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    SegmentReference,
    UpdateSegmentInput,
    new_update_segment_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-segment group-label:"Resend"
# dex:explanation text:"Return the projected SegmentReference."
class _CompleteUpdateSegment(dex.Step[MutationResult[SegmentReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateSegment"

    def execute(self, context: dex.Context, input: MutationResult[SegmentReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateSegmentFlow(dex.Flow[UpdateSegmentInput]):
    """Update segment in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateSegment()
        self._action = new_update_segment_step(
            step_type="UpdateSegment",
            step_input_type=UpdateSegmentInput,
            annotations={
                "groupId": "update-segment",
                "groupLabel": "Resend",
                "explanation": "Update segment in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateSegment"

    def get_steps(self) -> dex.StepList[UpdateSegmentInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
