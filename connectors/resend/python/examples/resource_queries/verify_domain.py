# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Verify domain in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import Connection, DomainReference, VerifyDomainInput, new_verify_domain_step

CONNECTION_NAME = "resend"


# dex:group group-id:verify-domain group-label:"Resend"
# dex:explanation text:"Return the projected DomainReference."
class _CompleteVerifyDomain(dex.Step[MutationResult[DomainReference]]):
    def get_step_type(self) -> str:
        return "ReturnVerifyDomain"

    def execute(self, context: dex.Context, input: MutationResult[DomainReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class VerifyDomainFlow(dex.Flow[VerifyDomainInput]):
    """Verify domain in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteVerifyDomain()
        self._action = new_verify_domain_step(
            step_type="VerifyDomain",
            step_input_type=VerifyDomainInput,
            annotations={
                "groupId": "verify-domain",
                "groupLabel": "Resend",
                "explanation": "Verify domain in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            verification_started=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendVerifyDomain"

    def get_steps(self) -> dex.StepList[VerifyDomainInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
