# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List logs from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, ListLogsInput, RequestLogPage, new_list_logs_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-logs group-label:"Resend"
# dex:explanation text:"Return the projected RequestLogPage."
class _CompleteListLogs(dex.Step[QueryResult[RequestLogPage]]):
    def get_step_type(self) -> str:
        return "ReturnListLogs"

    def execute(self, context: dex.Context, input: QueryResult[RequestLogPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListLogsFlow(dex.Flow[ListLogsInput]):
    """List logs from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListLogs()
        self._read = new_list_logs_step(
            step_type="ListLogs",
            step_input_type=ListLogsInput,
            annotations={
                "groupId": "list-logs",
                "groupLabel": "Resend",
                "explanation": "List logs from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListLogs"

    def get_steps(self) -> dex.StepList[ListLogsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
