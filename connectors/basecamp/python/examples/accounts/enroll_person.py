# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Enroll an existing or new account person using the named Basecamp connection."""

import dex
from dex_connectors.sdk import MutationResult

import dex_connectors.basecamp as basecamp

CONNECTION_NAME = "basecamp"


# dex:group group-id:basecamp group-label:"Basecamp"
# dex:explanation text:"Return the result confirmed by Basecamp."
class _Complete(dex.Step[MutationResult[basecamp.EnrollmentResult]]):
    def get_step_type(self) -> str:
        return "ReturnEnrollPerson"

    def execute(
        self, context: dex.Context, input: MutationResult[basecamp.EnrollmentResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class EnrollPersonFlow(dex.Flow[basecamp.EnrollPersonInput]):
    """Enroll an existing or new account person within the configured send cap."""

    def __init__(self, connection: basecamp.Connection) -> None:
        self.complete = _Complete()
        self.operation = basecamp.new_enroll_person_step(
            step_type="EnrollPerson",
            step_input_type=basecamp.EnrollPersonInput,
            annotations={
                "groupId": "basecamp",
                "groupLabel": "Basecamp",
                "explanation": "Enroll an existing or new account person in the selected account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            enrolled=self.complete,
        )

    def get_flow_type(self) -> str:
        return "BasecampEnrollPersonPython"

    def get_steps(self) -> dex.StepList[basecamp.EnrollPersonInput]:
        return dex.StepList.start_step(self.operation).other_steps(self.complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
