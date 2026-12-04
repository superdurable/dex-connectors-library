# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Batch add suppressions in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    BatchAddSuppressionsInput,
    Connection,
    SuppressionBatch,
    new_batch_add_suppressions_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:batch-add-suppressions group-label:"Resend"
# dex:explanation text:"Return the projected SuppressionBatch."
class _CompleteBatchAddSuppressions(dex.Step[MutationResult[SuppressionBatch]]):
    def get_step_type(self) -> str:
        return "ReturnBatchAddSuppressions"

    def execute(self, context: dex.Context, input: MutationResult[SuppressionBatch]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class BatchAddSuppressionsFlow(dex.Flow[BatchAddSuppressionsInput]):
    """Batch add suppressions in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteBatchAddSuppressions()
        self._action = new_batch_add_suppressions_step(
            step_type="BatchAddSuppressions",
            step_input_type=BatchAddSuppressionsInput,
            annotations={
                "groupId": "batch-add-suppressions",
                "groupLabel": "Resend",
                "explanation": "Batch add suppressions in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            added=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendBatchAddSuppressions"

    def get_steps(self) -> dex.StepList[BatchAddSuppressionsInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
