# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Add contact to segment in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    ContactSegmentInput,
    ContactSegmentReference,
    new_add_contact_to_segment_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:add-contact-to-segment group-label:"Resend"
# dex:explanation text:"Return the projected ContactSegmentReference."
class _CompleteAddContactToSegment(dex.Step[MutationResult[ContactSegmentReference]]):
    def get_step_type(self) -> str:
        return "ReturnAddContactToSegment"

    def execute(
        self, context: dex.Context, input: MutationResult[ContactSegmentReference]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddContactToSegmentFlow(dex.Flow[ContactSegmentInput]):
    """Add contact to segment in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteAddContactToSegment()
        self._action = new_add_contact_to_segment_step(
            step_type="AddContactToSegment",
            step_input_type=ContactSegmentInput,
            annotations={
                "groupId": "add-contact-to-segment",
                "groupLabel": "Resend",
                "explanation": "Add contact to segment in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            added=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendAddContactToSegment"

    def get_steps(self) -> dex.StepList[ContactSegmentInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
