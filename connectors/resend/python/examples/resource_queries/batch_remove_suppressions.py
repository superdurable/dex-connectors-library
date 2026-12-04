# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Batch remove suppressions in Resend."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.resend import (
    BatchRemoveSuppressionsInput,
    Connection,
    RemovedSuppressionBatch,
    new_batch_remove_suppressions_step,
)

CONNECTION_NAME = "resend"


# dex:group group-id:batch-remove-suppressions group-label:"Resend"
# dex:explanation text:"Return the projected RemovedSuppressionBatch."
class _CompleteBatchRemoveSuppressions(dex.Step[MutationResult[RemovedSuppressionBatch]]):
    def get_step_type(self) -> str:
        return "ReturnBatchRemoveSuppressions"

    def execute(
        self, context: dex.Context, input: MutationResult[RemovedSuppressionBatch]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class BatchRemoveSuppressionsFlow(dex.Flow[BatchRemoveSuppressionsInput]):
    """Batch remove suppressions in Resend."""

    def __init__(self, connection: Connection) -> None:
        self._complete = _CompleteBatchRemoveSuppressions()
        self._action = new_batch_remove_suppressions_step(
            step_type="BatchRemoveSuppressions",
            step_input_type=BatchRemoveSuppressionsInput,
            annotations={
                "groupId": "batch-remove-suppressions",
                "groupLabel": "Resend",
                "explanation": "Batch remove suppressions in Resend.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            removed=self._complete,
        )

    def get_flow_type(self) -> str:
        return "PythonResendBatchRemoveSuppressions"

    def get_steps(self) -> dex.StepList[BatchRemoveSuppressionsInput]:
        return dex.StepList.start_step(self._action).other_steps(self._complete)
