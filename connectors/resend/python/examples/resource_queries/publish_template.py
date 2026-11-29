# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Publish template in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    Connection,
    PublishTemplateInput,
    TemplateReference,
    new_publish_template_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:publish-template group-label:"Resend"
# dex:explanation text:"Return the projected TemplateReference."
class _CompletePublishTemplate(dex.Step[MutationResult[TemplateReference]]):
    def get_step_type(self) -> str:
        return "ReturnPublishTemplate"

    def execute(self, context: dex.Context, input: MutationResult[TemplateReference]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PublishTemplateFlow(dex.Flow[PublishTemplateInput]):
    """Publish template in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompletePublishTemplate()
        self._action = new_publish_template_step(
            step_type="PublishTemplate",
            step_input_type=PublishTemplateInput,
            annotations={
                "groupId": "publish-template",
                "groupLabel": "Resend",
                "explanation": "Publish template in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            published=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendPublishTemplate"

    def get_steps(self) -> dex.StepList[PublishTemplateInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
