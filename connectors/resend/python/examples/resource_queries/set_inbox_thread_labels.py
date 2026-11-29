# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Set inbox thread labels in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    ChangeInboxThreadLabelsInput,
    Connection,
    InboxThreadLabelList,
    new_set_inbox_thread_labels_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:set-inbox-thread-labels group-label:"Resend"
# dex:explanation text:"Return the projected InboxThreadLabelList."
class _CompleteSetInboxThreadLabels(dex.Step[MutationResult[InboxThreadLabelList]]):
    def get_step_type(self) -> str:
        return "ReturnSetInboxThreadLabels"

    def execute(self, context: dex.Context, input: MutationResult[InboxThreadLabelList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetInboxThreadLabelsFlow(dex.Flow[ChangeInboxThreadLabelsInput]):
    """Set inbox thread labels in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteSetInboxThreadLabels()
        self._action = new_set_inbox_thread_labels_step(
            step_type="SetInboxThreadLabels",
            step_input_type=ChangeInboxThreadLabelsInput,
            annotations={
                "groupId": "set-inbox-thread-labels",
                "groupLabel": "Resend",
                "explanation": "Set inbox thread labels in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendSetInboxThreadLabels"

    def get_steps(self) -> dex.StepList[ChangeInboxThreadLabelsInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
