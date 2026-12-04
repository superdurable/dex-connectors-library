# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create contact in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    ContactReference,
    CreateContactInput,
    new_create_contact_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-contact group-label:"Resend"
# dex:explanation text:"Return the projected ContactReference."
class _CompleteCreateContact(dex.Step[MutationResult[ContactReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateContact"

    def execute(self, context: dex.Context, input: MutationResult[ContactReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContactFlow(dex.Flow[CreateContactInput]):
    """Create contact in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateContact()
        self._action = new_create_contact_step(
            step_type="CreateContact",
            step_input_type=CreateContactInput,
            annotations={
                "groupId": "create-contact",
                "groupLabel": "Resend",
                "explanation": "Create contact in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateContact"

    def get_steps(self) -> dex.StepList[CreateContactInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
