# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete domain in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import Connection, DeletedDomain, DeleteDomainInput, new_delete_domain_step

CONNECTION_NAME = "resend"


# dex:group group-id:delete-domain group-label:"Resend"
# dex:explanation text:"Return the projected DeletedDomain."
class _CompleteDeleteDomain(dex.Step[MutationResult[DeletedDomain]]):
    def get_step_type(self) -> str:
        return "ReturnDeleteDomain"

    def execute(self, context: dex.Context, input: MutationResult[DeletedDomain]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteDomainFlow(dex.Flow[DeleteDomainInput]):
    """Delete domain in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteDeleteDomain()
        self._delete = new_delete_domain_step(
            step_type="DeleteDomain",
            step_input_type=DeleteDomainInput,
            annotations={
                "groupId": "delete-domain",
                "groupLabel": "Resend",
                "explanation": "Delete domain in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDeleteDomain"

    def get_steps(self) -> dex.StepList[DeleteDomainInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._complete)
