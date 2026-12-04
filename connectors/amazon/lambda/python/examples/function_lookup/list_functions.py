# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List one page of function names and ARNs."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.amazon_lambda import Connection, FunctionPage, ListFunctionsInput, new_list_functions_step


# dex:group group-id:lambda group-label:"Amazon Lambda"
# dex:explanation text:"Return the confirmed Lambda result."
class CompleteListFunctions(dex.Step[QueryResult[FunctionPage]]):
    """Complete the selected operation."""

    def execute(self, context: dex.Context, input: QueryResult[FunctionPage]) -> dex.StepDecision:
        """Return the provider result to the caller."""
        return dex.graceful_complete(input.value)


class ListFunctionsFlow(dex.Flow[ListFunctionsInput]):
    """List one page of function names and ARNs."""

    def __init__(self, connection: Connection) -> None:
        self.complete = CompleteListFunctions()
        self.operation = new_list_functions_step(
            step_type="CallListFunctions",
            step_input_type=ListFunctionsInput,
            annotations={
                "groupId": "lambda",
                "groupLabel": "Amazon Lambda",
                "explanation": "List one page of function names and ARNs.",
            },
            connection=connection,
            connection_name="amazon-lambda",
            map_to_operation_input=lambda value: value,
            listed=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the registered Flow identity."""
        return "AmazonLambdaListFunctionsPython"

    def get_steps(self) -> dex.StepList[ListFunctionsInput]:
        """Register the provider and completion Steps."""
        return dex.StepList.start_step(self.operation).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Declare the Flow persistence schema."""
        return dex.PersistenceSchema.of()
