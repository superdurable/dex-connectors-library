# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update contact property in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    ContactPropertyReference,
    UpdateContactPropertyInput,
    new_update_contact_property_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-contact-property group-label:"Resend"
# dex:explanation text:"Return the projected ContactPropertyReference."
class _CompleteUpdateContactProperty(dex.Step[MutationResult[ContactPropertyReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateContactProperty"

    def execute(
        self, context: dex.Context, input: MutationResult[ContactPropertyReference]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateContactPropertyFlow(dex.Flow[UpdateContactPropertyInput]):
    """Update contact property in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateContactProperty()
        self._action = new_update_contact_property_step(
            step_type="UpdateContactProperty",
            step_input_type=UpdateContactPropertyInput,
            annotations={
                "groupId": "update-contact-property",
                "groupLabel": "Resend",
                "explanation": "Update contact property in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateContactProperty"

    def get_steps(self) -> dex.StepList[UpdateContactPropertyInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
