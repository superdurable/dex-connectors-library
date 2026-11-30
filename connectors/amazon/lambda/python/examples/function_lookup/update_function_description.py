# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Replace the description of the named function."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.amazon_lambda import (
    Connection,
    FunctionDetails,
    UpdateFunctionDescriptionInput,
    new_update_function_description_step,
)


# dex:group group-id:lambda group-label:"Amazon Lambda"
# dex:explanation text:"Return the confirmed Lambda result."
class CompleteUpdateFunctionDescription(dex.Step[MutationResult[FunctionDetails]]):
    """Complete the selected operation."""

    def execute(self, context: dex.Context, input: MutationResult[FunctionDetails]) -> dex.StepDecision:
        """Return the provider result to the caller."""
        return dex.graceful_complete(input.value)


class UpdateFunctionDescriptionFlow(dex.Flow[UpdateFunctionDescriptionInput]):
    """Replace the description of the named function."""

    def __init__(self, connection: Connection) -> None:
        self.complete = CompleteUpdateFunctionDescription()
        self.operation = new_update_function_description_step(
            step_type="CallUpdateFunctionDescription",
            step_input_type=UpdateFunctionDescriptionInput,
            annotations={
                "groupId": "lambda",
                "groupLabel": "Amazon Lambda",
                "explanation": "Replace the description of the named function.",
            },
            connection=connection,
            connection_name="amazon-lambda",
            map_to_operation_input=lambda value: value,
            updated=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered Flow identity."""
        return "AmazonLambdaUpdateFunctionDescriptionPython"

    def get_steps(self) -> dex.StepList[UpdateFunctionDescriptionInput]:
        """Register the provider and completion Steps."""
        return dex.StepList.start_step(self.operation).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Declare the Flow persistence schema."""
        return dex.PersistenceSchema.of()
