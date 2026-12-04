# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Remove inbox thread label in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    InboxThreadLabelList,
    RemoveInboxThreadLabelInput,
    new_remove_inbox_thread_label_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:remove-inbox-thread-label group-label:"Resend"
# dex:explanation text:"Return the projected InboxThreadLabelList."
class _CompleteRemoveInboxThreadLabel(dex.Step[MutationResult[InboxThreadLabelList]]):
    def get_step_type(self) -> str:
        return "ReturnRemoveInboxThreadLabel"

    def execute(self, context: dex.Context, input: MutationResult[InboxThreadLabelList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RemoveInboxThreadLabelFlow(dex.Flow[RemoveInboxThreadLabelInput]):
    """Remove inbox thread label in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteRemoveInboxThreadLabel()
        self._action = new_remove_inbox_thread_label_step(
            step_type="RemoveInboxThreadLabel",
            step_input_type=RemoveInboxThreadLabelInput,
            annotations={
                "groupId": "remove-inbox-thread-label",
                "groupLabel": "Resend",
                "explanation": "Remove inbox thread label in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendRemoveInboxThreadLabel"

    def get_steps(self) -> dex.StepList[RemoveInboxThreadLabelInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
