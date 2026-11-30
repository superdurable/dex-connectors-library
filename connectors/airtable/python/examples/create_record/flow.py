# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Create one explicitly selected Airtable record through Dex."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.airtable import Connection, CreateRecordInput, Record, new_create_record_step

CONNECTION_NAME = "airtable-record-intake"


# dex:group group-id:airtable group-label:"Airtable"
# dex:explanation text:"Return the record ID confirmed by Airtable."
class _FinishCreation(dex.Step[MutationResult[Record]]):
    def get_step_type(self) -> str:
        return "FinishAirtableCreation"

    def execute(self, context: dex.Context, input: MutationResult[Record]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateRecordFlow(dex.Flow[CreateRecordInput]):
    """Create a record with the supplied fields in the selected base and table."""

    def __init__(self, connection: Connection) -> None:
        self._finish = _FinishCreation()
        self._create = new_create_record_step(
            step_type="CreateAirtableRecord",
            step_input_type=CreateRecordInput,
            annotations={
                "groupId": "airtable",
                "groupLabel": "Airtable",
                "explanation": "Create the requested record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            created=self._finish,
        )

    def get_flow_type(self) -> str:
        return "PythonAirtableCreateRecord"

    def get_steps(self) -> dex.StepList[CreateRecordInput]:
        return dex.StepList.start_step(self._create).other_steps(self._finish)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
