# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List contact segments from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    ListContactSegmentsInput,
    SegmentPage,
    new_list_contact_segments_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-contact-segments group-label:"Resend"
# dex:explanation text:"Return the projected SegmentPage."
class _CompleteListContactSegments(dex.Step[QueryResult[SegmentPage]]):
    def get_step_type(self) -> str:
        return "ReturnListContactSegments"

    def execute(self, context: dex.Context, input: QueryResult[SegmentPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactSegmentsFlow(dex.Flow[ListContactSegmentsInput]):
    """List contact segments from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListContactSegments()
        self._read = new_list_contact_segments_step(
            step_type="ListContactSegments",
            step_input_type=ListContactSegmentsInput,
            annotations={
                "groupId": "list-contact-segments",
                "groupLabel": "Resend",
                "explanation": "List contact segments from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListContactSegments"

    def get_steps(self) -> dex.StepList[ListContactSegmentsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
