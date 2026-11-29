# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List contact imports from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import (
    Connection,
    ContactImportPage,
    ListContactImportsInput,
    new_list_contact_imports_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:list-contact-imports group-label:"Resend"
# dex:explanation text:"Return the projected ContactImportPage."
class _CompleteListContactImports(dex.Step[QueryResult[ContactImportPage]]):
    def get_step_type(self) -> str:
        return "ReturnListContactImports"

    def execute(self, context: dex.Context, input: QueryResult[ContactImportPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListContactImportsFlow(dex.Flow[ListContactImportsInput]):
    """List contact imports from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListContactImports()
        self._read = new_list_contact_imports_step(
            step_type="ListContactImports",
            step_input_type=ListContactImportsInput,
            annotations={
                "groupId": "list-contact-imports",
                "groupLabel": "Resend",
                "explanation": "List contact imports from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListContactImports"

    def get_steps(self) -> dex.StepList[ListContactImportsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
