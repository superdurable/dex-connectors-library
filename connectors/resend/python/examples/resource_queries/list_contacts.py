# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List contacts from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, ContactPage, ListContactsInput, new_list_contacts_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-contacts group-label:"Resend"
# dex:explanation text:"Return the projected ContactPage."
class _CompleteListContacts(dex.Step[QueryResult[ContactPage]]):
    def get_step_type(self) -> str:
        return "ReturnListContacts"

    def execute(self, context: dex.Context, input: QueryResult[ContactPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactsFlow(dex.Flow[ListContactsInput]):
    """List contacts from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListContacts()
        self._read = new_list_contacts_step(
            step_type="ListContacts",
            step_input_type=ListContactsInput,
            annotations={
                "groupId": "list-contacts",
                "groupLabel": "Resend",
                "explanation": "List contacts from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListContacts"

    def get_steps(self) -> dex.StepList[ListContactsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
