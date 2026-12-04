# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create domain claim in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    CreateDomainClaimInput,
    DomainClaim,
    new_create_domain_claim_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-domain-claim group-label:"Resend"
# dex:explanation text:"Return the projected DomainClaim."
class _CompleteCreateDomainClaim(dex.Step[MutationResult[DomainClaim]]):
    def get_step_type(self) -> str:
        return "ReturnCreateDomainClaim"

    def execute(self, context: dex.Context, input: MutationResult[DomainClaim]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateDomainClaimFlow(dex.Flow[CreateDomainClaimInput]):
    """Create domain claim in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateDomainClaim()
        self._action = new_create_domain_claim_step(
            step_type="CreateDomainClaim",
            step_input_type=CreateDomainClaimInput,
            annotations={
                "groupId": "create-domain-claim",
                "groupLabel": "Resend",
                "explanation": "Create domain claim in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateDomainClaim"

    def get_steps(self) -> dex.StepList[CreateDomainClaimInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
