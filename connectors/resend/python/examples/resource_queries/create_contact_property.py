# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create contact property in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    ContactPropertyReference,
    CreateContactPropertyInput,
    new_create_contact_property_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-contact-property group-label:"Resend"
# dex:explanation text:"Return the projected ContactPropertyReference."
class _CompleteCreateContactProperty(dex.Step[MutationResult[ContactPropertyReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateContactProperty"

    def execute(
        self, context: dex.Context, input: MutationResult[ContactPropertyReference]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateContactPropertyFlow(dex.Flow[CreateContactPropertyInput]):
    """Create contact property in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateContactProperty()
        self._action = new_create_contact_property_step(
            step_type="CreateContactProperty",
            step_input_type=CreateContactPropertyInput,
            annotations={
                "groupId": "create-contact-property",
                "groupLabel": "Resend",
                "explanation": "Create contact property in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateContactProperty"

    def get_steps(self) -> dex.StepList[CreateContactPropertyInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
