# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get domain claim from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, DomainClaim, GetDomainClaimInput, new_get_domain_claim_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-domain-claim group-label:"Resend"
# dex:explanation text:"Return the projected DomainClaim."
class _CompleteGetDomainClaim(dex.Step[QueryResult[DomainClaim]]):
    def get_step_type(self) -> str:
        return "ReturnGetDomainClaim"

    def execute(self, context: dex.Context, input: QueryResult[DomainClaim]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetDomainClaimFlow(dex.Flow[GetDomainClaimInput]):
    """Get domain claim from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetDomainClaim()
        self._read = new_get_domain_claim_step(
            step_type="GetDomainClaim",
            step_input_type=GetDomainClaimInput,
            annotations={
                "groupId": "get-domain-claim",
                "groupLabel": "Resend",
                "explanation": "Get domain claim from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetDomainClaim"

    def get_steps(self) -> dex.StepList[GetDomainClaimInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
