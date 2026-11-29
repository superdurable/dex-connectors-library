# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete contact property in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    DeleteContactPropertyInput,
    DeletedContactProperty,
    new_delete_contact_property_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:delete-contact-property group-label:"Resend"
# dex:explanation text:"Return the projected DeletedContactProperty."
class _CompleteDeleteContactProperty(dex.Step[MutationResult[DeletedContactProperty]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteContactProperty"

    def execute(
        self, context: dex.Context, input: MutationResult[DeletedContactProperty]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactPropertyFlow(dex.Flow[DeleteContactPropertyInput]):
    """Delete contact property in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteContactProperty()
        self._delete = new_delete_contact_property_step(
            step_type="DeleteContactProperty",
            step_input_type=DeleteContactPropertyInput,
            annotations={
                "groupId": "delete-contact-property",
                "groupLabel": "Resend",
                "explanation": "Delete contact property in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteContactProperty"

    def get_steps(self) -> dex.StepList[DeleteContactPropertyInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
