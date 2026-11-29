# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get domain from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, Domain, GetDomainInput, new_get_domain_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-domain group-label:"Resend"
# dex:explanation text:"Return the projected Domain."
class _CompleteGetDomain(dex.Step[QueryResult[Domain]]):
    def get_step_type(self) -> str:
        return "ReturnGetDomain"

    def execute(self, context: dex.Context, input: QueryResult[Domain]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetDomainFlow(dex.Flow[GetDomainInput]):
    """Get domain from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetDomain()
        self._read = new_get_domain_step(
            step_type="GetDomain",
            step_input_type=GetDomainInput,
            annotations={
                "groupId": "get-domain",
                "groupLabel": "Resend",
                "explanation": "Get domain from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetDomain"

    def get_steps(self) -> dex.StepList[GetDomainInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
