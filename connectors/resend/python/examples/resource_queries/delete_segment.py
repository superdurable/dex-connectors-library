# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete segment in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import Connection, DeletedSegment, DeleteSegmentInput, new_delete_segment_step

CONNECTION_NAME = "resend"


# dex:group group-id:delete-segment group-label:"Resend"
# dex:explanation text:"Return the projected DeletedSegment."
class _CompleteDeleteSegment(dex.Step[MutationResult[DeletedSegment]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteSegment"

    def execute(self, context: dex.Context, input: MutationResult[DeletedSegment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteSegmentFlow(dex.Flow[DeleteSegmentInput]):
    """Delete segment in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteSegment()
        self._delete = new_delete_segment_step(
            step_type="DeleteSegment",
            step_input_type=DeleteSegmentInput,
            annotations={
                "groupId": "delete-segment",
                "groupLabel": "Resend",
                "explanation": "Delete segment in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteSegment"

    def get_steps(self) -> dex.StepList[DeleteSegmentInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
