# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update contact in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    ContactReference,
    UpdateContactInput,
    new_update_contact_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-contact group-label:"Resend"
# dex:explanation text:"Return the projected ContactReference."
class _CompleteUpdateContact(dex.Step[MutationResult[ContactReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateContact"

    def execute(self, context: dex.Context, input: MutationResult[ContactReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactFlow(dex.Flow[UpdateContactInput]):
    """Update contact in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateContact()
        self._action = new_update_contact_step(
            step_type="UpdateContact",
            step_input_type=UpdateContactInput,
            annotations={
                "groupId": "update-contact",
                "groupLabel": "Resend",
                "explanation": "Update contact in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateContact"

    def get_steps(self) -> dex.StepList[UpdateContactInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
