# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update topic in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    TopicReference,
    UpdateTopicInput,
    new_update_topic_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-topic group-label:"Resend"
# dex:explanation text:"Return the projected TopicReference."
class _CompleteUpdateTopic(dex.Step[MutationResult[TopicReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateTopic"

    def execute(self, context: dex.Context, input: MutationResult[TopicReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateTopicFlow(dex.Flow[UpdateTopicInput]):
    """Update topic in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateTopic()
        self._action = new_update_topic_step(
            step_type="UpdateTopic",
            step_input_type=UpdateTopicInput,
            annotations={
                "groupId": "update-topic",
                "groupLabel": "Resend",
                "explanation": "Update topic in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateTopic"

    def get_steps(self) -> dex.StepList[UpdateTopicInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
