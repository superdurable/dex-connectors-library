# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Delete one explicitly selected Airtable record through Dex."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.airtable import Connection, DeletedRecord, DeleteRecordInput, new_delete_record_step

CONNECTION_NAME = "airtable-record-cleanup"


# dex:group group-id:airtable group-label:"Airtable"
# dex:explanation text:"Return the record ID confirmed by Airtable."
class _FinishDeletion(dex.Step[MutationResult[DeletedRecord]]):
    def get_step_type(self) -> str:
        return "FinishAirtableDeletion"

    def execute(self, context: dex.Context, input: MutationResult[DeletedRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteRecordFlow(dex.Flow[DeleteRecordInput]):
    """Delete the record identified by the supplied base, table, and record IDs."""

    def __init__(self, connection: Connection) -> None:
        self._finish = _FinishDeletion()
        self._delete = new_delete_record_step(
            step_type="DeleteAirtableRecord",
            step_input_type=DeleteRecordInput,
            annotations={
                "groupId": "airtable",
                "groupLabel": "Airtable",
                "explanation": "Delete the selected record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda request: request,
            deleted=self._finish,
        )

    def get_flow_type(self) -> str:
        return "PythonAirtableDeleteRecord"

    def get_steps(self) -> dex.StepList[DeleteRecordInput]:
        return dex.StepList.start_step(self._delete).other_steps(self._finish)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        return dex.PersistenceSchema.of()
