# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Add inbox thread labels in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    ChangeInboxThreadLabelsInput,
    Connection,
    InboxThreadLabelList,
    new_add_inbox_thread_labels_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:add-inbox-thread-labels group-label:"Resend"
# dex:explanation text:"Return the projected InboxThreadLabelList."
class _CompleteAddInboxThreadLabels(dex.Step[MutationResult[InboxThreadLabelList]]):
    def get_step_type(self) -> str:
        return "ReturnAddInboxThreadLabels"

    def execute(self, context: dex.Context, input: MutationResult[InboxThreadLabelList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AddInboxThreadLabelsFlow(dex.Flow[ChangeInboxThreadLabelsInput]):
    """Add inbox thread labels in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteAddInboxThreadLabels()
        self._action = new_add_inbox_thread_labels_step(
            step_type="AddInboxThreadLabels",
            step_input_type=ChangeInboxThreadLabelsInput,
            annotations={
                "groupId": "add-inbox-thread-labels",
                "groupLabel": "Resend",
                "explanation": "Add inbox thread labels in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendAddInboxThreadLabels"

    def get_steps(self) -> dex.StepList[ChangeInboxThreadLabelsInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
