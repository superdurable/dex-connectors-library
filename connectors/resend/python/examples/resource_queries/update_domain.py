# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Update domain in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    DomainReference,
    UpdateDomainInput,
    new_update_domain_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:update-domain group-label:"Resend"
# dex:explanation text:"Return the projected DomainReference."
class _CompleteUpdateDomain(dex.Step[MutationResult[DomainReference]]):
    def get_step_type(self) -> str:
        return "ReturnUpdateDomain"

    def execute(self, context: dex.Context, input: MutationResult[DomainReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateDomainFlow(dex.Flow[UpdateDomainInput]):
    """Update domain in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteUpdateDomain()
        self._action = new_update_domain_step(
            step_type="UpdateDomain",
            step_input_type=UpdateDomainInput,
            annotations={
                "groupId": "update-domain",
                "groupLabel": "Resend",
                "explanation": "Update domain in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendUpdateDomain"

    def get_steps(self) -> dex.StepList[UpdateDomainInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
