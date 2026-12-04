# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update inbox label in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    InboxLabelReference,
    UpdateInboxLabelInput,
    new_update_inbox_label_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-inbox-label group-label:"Resend"
# dex:explanation text:"Return the projected InboxLabelReference."
class _CompleteUpdateInboxLabel(dex.Step[MutationResult[InboxLabelReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateInboxLabel"

    def execute(self, context: dex.Context, input: MutationResult[InboxLabelReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateInboxLabelFlow(dex.Flow[UpdateInboxLabelInput]):
    """Update inbox label in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateInboxLabel()
        self._action = new_update_inbox_label_step(
            step_type="UpdateInboxLabel",
            step_input_type=UpdateInboxLabelInput,
            annotations={
                "groupId": "update-inbox-label",
                "groupLabel": "Resend",
                "explanation": "Update inbox label in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateInboxLabel"

    def get_steps(self) -> dex.StepList[UpdateInboxLabelInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
