# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List domains from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, DomainPage, ListDomainsInput, new_list_domains_step

CONNECTION_NAME = "resend"


# dex:group group-id:list-domains group-label:"Resend"
# dex:explanation text:"Return the projected DomainPage."
class _CompleteListDomains(dex.Step[QueryResult[DomainPage]]):
    def get_step_type(self) -> str:
        return "ReturnListDomains"

    def execute(self, context: dex.Context, input: QueryResult[DomainPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListDomainsFlow(dex.Flow[ListDomainsInput]):
    """List domains from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteListDomains()
        self._read = new_list_domains_step(
            step_type="ListDomains",
            step_input_type=ListDomainsInput,
            annotations={
                "groupId": "list-domains",
                "groupLabel": "Resend",
                "explanation": "List domains from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendListDomains"

    def get_steps(self) -> dex.StepList[ListDomainsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
