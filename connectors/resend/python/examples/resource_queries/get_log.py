# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get log from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, GetLogInput, RequestLog, new_get_log_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-log group-label:"Resend"
# dex:explanation text:"Return the projected RequestLog."
class _CompleteGetLog(dex.Step[QueryResult[RequestLog]]):
    def get_step_type(self) -> str:
        return "ReturnGetLog"

    def execute(self, context: dex.Context, input: QueryResult[RequestLog]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetLogFlow(dex.Flow[GetLogInput]):
    """Get log from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetLog()
        self._read = new_get_log_step(
            step_type="GetLog",
            step_input_type=GetLogInput,
            annotations={"groupId": "get-log", "groupLabel": "Resend", "explanation": "Get log from Resend."},
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetLog"

    def get_steps(self) -> dex.StepList[GetLogInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
