# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List topics from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, ListTopicsInput, TopicPage, new_list_topics_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-topics group-label:"Resend"
# dex:explanation text:"Return the projected TopicPage."
class _CompleteListTopics(dex.Step[QueryResult[TopicPage]]):
    def get_step_type(self) -> str:
        return "ReturnListTopics"

    def execute(self, context: dex.Context, input: QueryResult[TopicPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListTopicsFlow(dex.Flow[ListTopicsInput]):
    """List topics from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListTopics()
        self._read = new_list_topics_step(
            step_type="ListTopics",
            step_input_type=ListTopicsInput,
            annotations={
                "groupId": "list-topics",
                "groupLabel": "Resend",
                "explanation": "List topics from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListTopics"

    def get_steps(self) -> dex.StepList[ListTopicsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
