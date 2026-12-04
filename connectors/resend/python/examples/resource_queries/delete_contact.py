# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete contact in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import Connection, DeleteContactInput, DeletedContact, new_delete_contact_step

CONNECTION_NAME = "resend"


# dex:group group-id:delete-contact group-label:"Resend"
# dex:explanation text:"Return the projected DeletedContact."
class _CompleteDeleteContact(dex.Step[MutationResult[DeletedContact]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteContact"

    def execute(self, context: dex.Context, input: MutationResult[DeletedContact]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteContactFlow(dex.Flow[DeleteContactInput]):
    """Delete contact in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteContact()
        self._delete = new_delete_contact_step(
            step_type="DeleteContact",
            step_input_type=DeleteContactInput,
            annotations={
                "groupId": "delete-contact",
                "groupLabel": "Resend",
                "explanation": "Delete contact in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteContact"

    def get_steps(self) -> dex.StepList[DeleteContactInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
