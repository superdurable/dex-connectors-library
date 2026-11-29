# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List suppressions from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    ListSuppressionsInput,
    SuppressionPage,
    new_list_suppressions_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-suppressions group-label:"Resend"
# dex:explanation text:"Return the projected SuppressionPage."
class _CompleteListSuppressions(dex.Step[QueryResult[SuppressionPage]]):
    def get_step_type(self) -> str:
        return "ReturnListSuppressions"

    def execute(self, context: dex.Context, input: QueryResult[SuppressionPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSuppressionsFlow(dex.Flow[ListSuppressionsInput]):
    """List suppressions from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListSuppressions()
        self._read = new_list_suppressions_step(
            step_type="ListSuppressions",
            step_input_type=ListSuppressionsInput,
            annotations={
                "groupId": "list-suppressions",
                "groupLabel": "Resend",
                "explanation": "List suppressions from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListSuppressions"

    def get_steps(self) -> dex.StepList[ListSuppressionsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
