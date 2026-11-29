# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Get email metrics from Resend."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.resend import Connection, EmailMetrics, GetEmailMetricsInput, new_get_email_metrics_step

CONNECTION_NAME = "resend"


# dex:group group-id:get-email-metrics group-label:"Resend"
# dex:explanation text:"Return the projected EmailMetrics."
class _CompleteGetEmailMetrics(dex.Step[QueryResult[EmailMetrics]]):
    def get_step_type(self) -> str:
        return "ReturnGetEmailMetrics"

    def execute(self, context: dex.Context, input: QueryResult[EmailMetrics]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetEmailMetricsFlow(dex.Flow[GetEmailMetricsInput]):
    """Get email metrics from Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteGetEmailMetrics()
        self._read = new_get_email_metrics_step(
            step_type="GetEmailMetrics",
            step_input_type=GetEmailMetricsInput,
            annotations={
                "groupId": "get-email-metrics",
                "groupLabel": "Resend",
                "explanation": "Get email metrics from Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendGetEmailMetrics"

    def get_steps(self) -> dex.StepList[GetEmailMetricsInput]:
        return dex.StepList.start_step(self._read).other_steps(self._complete)
