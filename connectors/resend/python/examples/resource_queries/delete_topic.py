# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete topic in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import Connection, DeletedTopic, DeleteTopicInput, new_delete_topic_step

CONNECTION_NAME = "resend"


# dex:group group-id:delete-topic group-label:"Resend"
# dex:explanation text:"Return the projected DeletedTopic."
class _CompleteDeleteTopic(dex.Step[MutationResult[DeletedTopic]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteTopic"

    def execute(self, context: dex.Context, input: MutationResult[DeletedTopic]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteTopicFlow(dex.Flow[DeleteTopicInput]):
    """Delete topic in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteTopic()
        self._delete = new_delete_topic_step(
            step_type="DeleteTopic",
            step_input_type=DeleteTopicInput,
            annotations={
                "groupId": "delete-topic",
                "groupLabel": "Resend",
                "explanation": "Delete topic in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteTopic"

    def get_steps(self) -> dex.StepList[DeleteTopicInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
