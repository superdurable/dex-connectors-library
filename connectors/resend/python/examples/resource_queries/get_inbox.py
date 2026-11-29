# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get inbox from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, GetInboxInput, Inbox, new_get_inbox_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-inbox group-label:"Resend"
# dex:explanation text:"Return the projected Inbox."
class _CompleteGetInbox(dex.Step[QueryResult[Inbox]]):
    def get_step_type(self) -> str:
        return "ReturnGetInbox"

    def execute(self, context: dex.Context, input: QueryResult[Inbox]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInboxFlow(dex.Flow[GetInboxInput]):
    """Get inbox from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetInbox()
        self._read = new_get_inbox_step(
            step_type="GetInbox",
            step_input_type=GetInboxInput,
            annotations={
                "groupId": "get-inbox",
                "groupLabel": "Resend",
                "explanation": "Get inbox from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetInbox"

    def get_steps(self) -> dex.StepList[GetInboxInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
