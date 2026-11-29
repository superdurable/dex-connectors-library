# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Remove contact from segment in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    ContactSegmentInput,
    RemovedContactSegment,
    new_remove_contact_from_segment_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:remove-contact-from-segment group-label:"Resend"
# dex:explanation text:"Return the projected RemovedContactSegment."
class _CompleteRemoveContactFromSegment(dex.Step[MutationResult[RemovedContactSegment]]):
    def get_step_type(self) -> str:
        return "ReturnRemoveContactFromSegment"

    def execute(self, context: dex.Context, input: MutationResult[RemovedContactSegment]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveContactFromSegmentFlow(dex.Flow[ContactSegmentInput]):
    """Remove contact from segment in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteRemoveContactFromSegment()
        self._action = new_remove_contact_from_segment_step(
            step_type="RemoveContactFromSegment",
            step_input_type=ContactSegmentInput,
            annotations={
                "groupId": "remove-contact-from-segment",
                "groupLabel": "Resend",
                "explanation": "Remove contact from segment in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            removed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendRemoveContactFromSegment"

    def get_steps(self) -> dex.StepList[ContactSegmentInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
