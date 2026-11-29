# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List segment contacts from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    ContactPage,
    ListSegmentContactsInput,
    new_list_segment_contacts_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-segment-contacts group-label:"Resend"
# dex:explanation text:"Return the projected ContactPage."
class _CompleteListSegmentContacts(dex.Step[QueryResult[ContactPage]]):
    def get_step_type(self) -> str:
        return "ReturnListSegmentContacts"

    def execute(self, context: dex.Context, input: QueryResult[ContactPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListSegmentContactsFlow(dex.Flow[ListSegmentContactsInput]):
    """List segment contacts from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListSegmentContacts()
        self._read = new_list_segment_contacts_step(
            step_type="ListSegmentContacts",
            step_input_type=ListSegmentContactsInput,
            annotations={
                "groupId": "list-segment-contacts",
                "groupLabel": "Resend",
                "explanation": "List segment contacts from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListSegmentContacts"

    def get_steps(self) -> dex.StepList[ListSegmentContactsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
