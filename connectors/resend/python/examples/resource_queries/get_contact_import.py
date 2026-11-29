# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get contact import from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    ContactImport,
    GetContactImportInput,
    new_get_contact_import_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:get-contact-import group-label:"Resend"
# dex:explanation text:"Return the projected ContactImport."
class _CompleteGetContactImport(dex.Step[QueryResult[ContactImport]]):
    def get_step_type(self) -> str:
        return "ReturnGetContactImport"

    def execute(self, context: dex.Context, input: QueryResult[ContactImport]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetContactImportFlow(dex.Flow[GetContactImportInput]):
    """Get contact import from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetContactImport()
        self._read = new_get_contact_import_step(
            step_type="GetContactImport",
            step_input_type=GetContactImportInput,
            annotations={
                "groupId": "get-contact-import",
                "groupLabel": "Resend",
                "explanation": "Get contact import from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetContactImport"

    def get_steps(self) -> dex.StepList[GetContactImportInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
