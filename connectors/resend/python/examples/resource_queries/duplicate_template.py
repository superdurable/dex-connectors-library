# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Duplicate template in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    DuplicateTemplateInput,
    TemplateReference,
    new_duplicate_template_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:duplicate-template group-label:"Resend"
# dex:explanation text:"Return the projected TemplateReference."
class _CompleteDuplicateTemplate(dex.Step[MutationResult[TemplateReference]]):
    def get_step_type(self) -> str:
        return "ReturnDuplicateTemplate"

    def execute(self, context: dex.Context, input: MutationResult[TemplateReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DuplicateTemplateFlow(dex.Flow[DuplicateTemplateInput]):
    """Duplicate template in Resend."""

    def __init__(self, connection: Connection, *, max_sends: int | None = None) -> None:
        self._complete = _CompleteDuplicateTemplate()
        self._action = new_duplicate_template_step(
            step_type="DuplicateTemplate",
            step_input_type=DuplicateTemplateInput,
            annotations={
                "groupId": "duplicate-template",
                "groupLabel": "Resend",
                "explanation": "Duplicate template in Resend.",
            },
            connection=connection,
            max_sends_override=max_sends,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            duplicated=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendDuplicateTemplate"

    def get_steps(self) -> dex.StepList[DuplicateTemplateInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
