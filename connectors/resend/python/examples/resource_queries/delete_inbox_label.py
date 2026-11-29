# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete inbox label in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    DeletedInboxLabel,
    DeleteInboxLabelInput,
    new_delete_inbox_label_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:delete-inbox-label group-label:"Resend"
# dex:explanation text:"Return the projected DeletedInboxLabel."
class _CompleteDeleteInboxLabel(dex.Step[MutationResult[DeletedInboxLabel]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteInboxLabel"

    def execute(self, context: dex.Context, input: MutationResult[DeletedInboxLabel]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteInboxLabelFlow(dex.Flow[DeleteInboxLabelInput]):
    """Delete inbox label in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteInboxLabel()
        self._delete = new_delete_inbox_label_step(
            step_type="DeleteInboxLabel",
            step_input_type=DeleteInboxLabelInput,
            annotations={
                "groupId": "delete-inbox-label",
                "groupLabel": "Resend",
                "explanation": "Delete inbox label in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteInboxLabel"

    def get_steps(self) -> dex.StepList[DeleteInboxLabelInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
