# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get topic from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, GetTopicInput, Topic, new_get_topic_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-topic group-label:"Resend"
# dex:explanation text:"Return the projected Topic."
class _CompleteGetTopic(dex.Step[QueryResult[Topic]]):
    def get_step_type(self) -> str:
        return "ReturnGetTopic"

    def execute(self, context: dex.Context, input: QueryResult[Topic]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetTopicFlow(dex.Flow[GetTopicInput]):
    """Get topic from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetTopic()
        self._read = new_get_topic_step(
            step_type="GetTopic",
            step_input_type=GetTopicInput,
            annotations={
                "groupId": "get-topic",
                "groupLabel": "Resend",
                "explanation": "Get topic from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetTopic"

    def get_steps(self) -> dex.StepList[GetTopicInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
