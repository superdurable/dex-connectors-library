# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get contact property from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    ContactProperty,
    GetContactPropertyInput,
    new_get_contact_property_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:get-contact-property group-label:"Resend"
# dex:explanation text:"Return the projected ContactProperty."
class _CompleteGetContactProperty(dex.Step[QueryResult[ContactProperty]]):
    def get_step_type(self) -> str:
        return "ReturnGetContactProperty"

    def execute(self, context: dex.Context, input: QueryResult[ContactProperty]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetContactPropertyFlow(dex.Flow[GetContactPropertyInput]):
    """Get contact property from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetContactProperty()
        self._read = new_get_contact_property_step(
            step_type="GetContactProperty",
            step_input_type=GetContactPropertyInput,
            annotations={
                "groupId": "get-contact-property",
                "groupLabel": "Resend",
                "explanation": "Get contact property from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetContactProperty"

    def get_steps(self) -> dex.StepList[GetContactPropertyInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
