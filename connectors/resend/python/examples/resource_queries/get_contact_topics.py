# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get contact topics from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    ContactTopicPage,
    GetContactTopicsInput,
    new_get_contact_topics_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:get-contact-topics group-label:"Resend"
# dex:explanation text:"Return the projected ContactTopicPage."
class _CompleteGetContactTopics(dex.Step[QueryResult[ContactTopicPage]]):
    def get_step_type(self) -> str:
        return "ReturnGetContactTopics"

    def execute(self, context: dex.Context, input: QueryResult[ContactTopicPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetContactTopicsFlow(dex.Flow[GetContactTopicsInput]):
    """Get contact topics from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetContactTopics()
        self._read = new_get_contact_topics_step(
            step_type="GetContactTopics",
            step_input_type=GetContactTopicsInput,
            annotations={
                "groupId": "get-contact-topics",
                "groupLabel": "Resend",
                "explanation": "Get contact topics from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetContactTopics"

    def get_steps(self) -> dex.StepList[GetContactTopicsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
