# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List contact properties from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    ContactPropertyPage,
    ListContactPropertiesInput,
    new_list_contact_properties_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-contact-properties group-label:"Resend"
# dex:explanation text:"Return the projected ContactPropertyPage."
class _CompleteListContactProperties(dex.Step[QueryResult[ContactPropertyPage]]):
    def get_step_type(self) -> str:
        return "ReturnListContactProperties"

    def execute(self, context: dex.Context, input: QueryResult[ContactPropertyPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactPropertiesFlow(dex.Flow[ListContactPropertiesInput]):
    """List contact properties from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListContactProperties()
        self._read = new_list_contact_properties_step(
            step_type="ListContactProperties",
            step_input_type=ListContactPropertiesInput,
            annotations={
                "groupId": "list-contact-properties",
                "groupLabel": "Resend",
                "explanation": "List contact properties from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListContactProperties"

    def get_steps(self) -> dex.StepList[ListContactPropertiesInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
