# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get contact from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, Contact, GetContactInput, new_get_contact_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-contact group-label:"Resend"
# dex:explanation text:"Return the projected Contact."
class _CompleteGetContact(dex.Step[QueryResult[Contact]]):
    def get_step_type(self) -> str:
        return "ReturnGetContact"

    def execute(self, context: dex.Context, input: QueryResult[Contact]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetContactFlow(dex.Flow[GetContactInput]):
    """Get contact from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetContact()
        self._read = new_get_contact_step(
            step_type="GetContact",
            step_input_type=GetContactInput,
            annotations={
                "groupId": "get-contact",
                "groupLabel": "Resend",
                "explanation": "Get contact from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetContact"

    def get_steps(self) -> dex.StepList[GetContactInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
