# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create domain in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    CreateDomainInput,
    DomainReference,
    new_create_domain_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:create-domain group-label:"Resend"
# dex:explanation text:"Return the projected DomainReference."
class _CompleteCreateDomain(dex.Step[MutationResult[DomainReference]]):
    def get_step_type(self) -> str:
        return "ReturnCreateDomain"

    def execute(self, context: dex.Context, input: MutationResult[DomainReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateDomainFlow(dex.Flow[CreateDomainInput]):
    """Create domain in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteCreateDomain()
        self._action = new_create_domain_step(
            step_type="CreateDomain",
            step_input_type=CreateDomainInput,
            annotations={
                "groupId": "create-domain",
                "groupLabel": "Resend",
                "explanation": "Create domain in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendCreateDomain"

    def get_steps(self) -> dex.StepList[CreateDomainInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
