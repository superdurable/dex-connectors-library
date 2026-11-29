# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify domain claim in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    DomainClaim,
    VerifyDomainClaimInput,
    new_verify_domain_claim_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:verify-domain-claim group-label:"Resend"
# dex:explanation text:"Return the projected DomainClaim."
class _CompleteVerifyDomainClaim(dex.Step[MutationResult[DomainClaim]]):
    def get_step_type(self) -> str:
        return "ReturnVerifyDomainClaim"

    def execute(self, context: dex.Context, input: MutationResult[DomainClaim]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class VerifyDomainClaimFlow(dex.Flow[VerifyDomainClaimInput]):
    """Verify domain claim in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteVerifyDomainClaim()
        self._action = new_verify_domain_claim_step(
            step_type="VerifyDomainClaim",
            step_input_type=VerifyDomainClaimInput,
            annotations={
                "groupId": "verify-domain-claim",
                "groupLabel": "Resend",
                "explanation": "Verify domain claim in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            verification_started=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendVerifyDomainClaim"

    def get_steps(self) -> dex.StepList[VerifyDomainClaimInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
