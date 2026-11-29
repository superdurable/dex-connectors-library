# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create topic in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    CreateTopicInput,
    TopicReference,
    new_create_topic_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-topic group-label:"Resend"
# dex:explanation text:"Return the projected TopicReference."
class _CompleteCreateTopic(dex.Step[MutationResult[TopicReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateTopic"

    def execute(self, context: dex.Context, input: MutationResult[TopicReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateTopicFlow(dex.Flow[CreateTopicInput]):
    """Create topic in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateTopic()
        self._action = new_create_topic_step(
            step_type="CreateTopic",
            step_input_type=CreateTopicInput,
            annotations={
                "groupId": "create-topic",
                "groupLabel": "Resend",
                "explanation": "Create topic in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateTopic"

    def get_steps(self) -> dex.StepList[CreateTopicInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
