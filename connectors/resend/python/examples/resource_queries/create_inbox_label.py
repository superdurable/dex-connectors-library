# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create inbox label in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    CreateInboxLabelInput,
    InboxLabelReference,
    new_create_inbox_label_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-inbox-label group-label:"Resend"
# dex:explanation text:"Return the projected InboxLabelReference."
class _CompleteCreateInboxLabel(dex.Step[MutationResult[InboxLabelReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateInboxLabel"

    def execute(self, context: dex.Context, input: MutationResult[InboxLabelReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateInboxLabelFlow(dex.Flow[CreateInboxLabelInput]):
    """Create inbox label in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateInboxLabel()
        self._action = new_create_inbox_label_step(
            step_type="CreateInboxLabel",
            step_input_type=CreateInboxLabelInput,
            annotations={
                "groupId": "create-inbox-label",
                "groupLabel": "Resend",
                "explanation": "Create inbox label in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateInboxLabel"

    def get_steps(self) -> dex.StepList[CreateInboxLabelInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
