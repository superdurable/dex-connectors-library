# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update contact topics in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    UpdateContactTopicsInput,
    UpdatedContactTopics,
    new_update_contact_topics_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-contact-topics group-label:"Resend"
# dex:explanation text:"Return the projected UpdatedContactTopics."
class _CompleteUpdateContactTopics(dex.Step[MutationResult[UpdatedContactTopics]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateContactTopics"

    def execute(self, context: dex.Context, input: MutationResult[UpdatedContactTopics]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactTopicsFlow(dex.Flow[UpdateContactTopicsInput]):
    """Update contact topics in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateContactTopics()
        self._action = new_update_contact_topics_step(
            step_type="UpdateContactTopics",
            step_input_type=UpdateContactTopicsInput,
            annotations={
                "groupId": "update-contact-topics",
                "groupLabel": "Resend",
                "explanation": "Update contact topics in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateContactTopics"

    def get_steps(self) -> dex.StepList[UpdateContactTopicsInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
