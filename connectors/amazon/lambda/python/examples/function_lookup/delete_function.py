# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete the explicitly named function and its versions and aliases."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.amazon_lambda import (
    Connection,
    DeleteFunctionInput,
    FunctionWriteResult,
    new_delete_function_step,
)


# dex:group group-id:lambda group-label:"Amazon Lambda"
# dex:explanation text:"Return the confirmed Lambda result."
class CompleteDeleteFunction(dex.Step[MutationResult[FunctionWriteResult]]):
    """Complete the selected operation."""

    def execute(self, context: dex.Context, input: MutationResult[FunctionWriteResult]) -> dex.StepDecision:
        """Return the provider result to the caller."""
        return dex.graceful_complete(input.value)


class DeleteFunctionFlow(dex.Flow[DeleteFunctionInput]):
    """Delete the explicitly named function and its versions and aliases."""

    def __init__(self, connection: Connection) -> None:
        self.complete = CompleteDeleteFunction()
        self.operation = new_delete_function_step(
            step_type="CallDeleteFunction",
            step_input_type=DeleteFunctionInput,
            annotations={
                "groupId": "lambda",
                "groupLabel": "Amazon Lambda",
                "explanation": "Delete the explicitly named function and its versions and aliases.",
            },
            connection=connection,
            connection_name="amazon-lambda",
            map_to_operation_input=lambda value: value,
            deleted=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered Flow identity."""
        return "AmazonLambdaDeleteFunctionPython"

    def get_steps(self) -> dex.StepList[DeleteFunctionInput]:
        """Register the provider and completion Steps."""
        return dex.StepList.start_step(self.operation).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Declare the Flow persistence schema."""
        return dex.PersistenceSchema.of()
