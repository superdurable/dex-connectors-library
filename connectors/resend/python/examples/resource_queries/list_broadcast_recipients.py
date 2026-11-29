# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List broadcast recipients from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    BroadcastRecipientPage,
    Connection,
    ListBroadcastRecipientsInput,
    new_list_broadcast_recipients_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-broadcast-recipients group-label:"Resend"
# dex:explanation text:"Return the projected BroadcastRecipientPage."
class _CompleteListBroadcastRecipients(dex.Step[QueryResult[BroadcastRecipientPage]]):
    def get_step_type(self) -> str:
        return "ReturnListBroadcastRecipients"

    def execute(self, context: dex.Context, input: QueryResult[BroadcastRecipientPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListBroadcastRecipientsFlow(dex.Flow[ListBroadcastRecipientsInput]):
    """List broadcast recipients from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListBroadcastRecipients()
        self._read = new_list_broadcast_recipients_step(
            step_type="ListBroadcastRecipients",
            step_input_type=ListBroadcastRecipientsInput,
            annotations={
                "groupId": "list-broadcast-recipients",
                "groupLabel": "Resend",
                "explanation": "List broadcast recipients from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListBroadcastRecipients"

    def get_steps(self) -> dex.StepList[ListBroadcastRecipientsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
