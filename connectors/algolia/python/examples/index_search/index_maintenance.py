# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""List indices or queue an update and deletion for a disposable record."""

from dataclasses import dataclass, field, replace

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.algolia import (
    Connection,
    IndexPage,
    ListIndicesInput,
    ObjectInput,
    ObjectRecord,
    PartialUpdateObjectInput,
    SavedObject,
    new_delete_object_step,
    new_get_object_step,
    new_list_indices_step,
    new_partial_update_object_step,
)

CONNECTION_NAME = "algolia"


@dataclass(frozen=True, slots=True)
class RecordMaintenanceRequest:
    """A disposable record and the new display name to set before deletion."""

    index_name: str = field(metadata={"dex_json_name": "indexName"})
    object_id: str = field(metadata={"dex_json_name": "objectID"})
    name: str


_MAINTENANCE_REQUEST = dex.Attribute("algolia-maintenance-request", RecordMaintenanceRequest)


def _to_partial_update_input(request: RecordMaintenanceRequest) -> PartialUpdateObjectInput:
    return PartialUpdateObjectInput(request.index_name, request.object_id, {"name": request.name})


# dex:group group-id:algolia group-label:"Algolia"
# dex:explanation text:"Return the page of index names and counts."
class _CompleteIndexListing(dex.Step[QueryResult[IndexPage]]):
    def execute(self, context: dex.Context, input: QueryResult[IndexPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


# dex:group group-id:algolia group-label:"Algolia"
# dex:explanation text:"Save the disposable record target and look up the record by ID."
class _StartMaintenance(dex.Step[RecordMaintenanceRequest]):
    def execute(self, context: dex.Context, input: RecordMaintenanceRequest) -> dex.StepDecision:
        _MAINTENANCE_REQUEST.set(context, input)
        return dex.go_to(
            dex.StepRef("GetAlgoliaExampleRecord"), ObjectInput(input.index_name, input.object_id)
        )


# dex:group group-id:algolia group-label:"Algolia"
# dex:explanation text:"Pass the requested absolute attributes to the update Step after lookup."
class _RecordFound(dex.Step[QueryResult[ObjectRecord]]):
    def execute(self, context: dex.Context, input: QueryResult[ObjectRecord]) -> dex.StepDecision:
        request = _MAINTENANCE_REQUEST.get(context)
        return dex.go_to(
            dex.StepRef("UpdateAlgoliaExampleRecord"), replace(request, object_id=input.value.object_id)
        )


# dex:group group-id:algolia group-label:"Algolia"
# dex:explanation text:"Queue removal of the disposable record after Algolia accepts the update."
class _UpdateQueued(dex.Step[MutationResult[SavedObject]]):
    def execute(self, context: dex.Context, input: MutationResult[SavedObject]) -> dex.StepDecision:
        request = _MAINTENANCE_REQUEST.get(context)
        return dex.go_to(
            dex.StepRef("DeleteAlgoliaExampleRecord"), ObjectInput(request.index_name, input.value.object_id)
        )


# dex:group group-id:algolia group-label:"Algolia"
# dex:explanation text:"Return the accepted deletion task and record ID."
class _DeletionQueued(dex.Step[MutationResult[SavedObject]]):
    def execute(self, context: dex.Context, input: MutationResult[SavedObject]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class IndexListingFlow(dex.Flow[ListIndicesInput]):
    """List one page of indices through the static Algolia connection."""

    def __init__(self, connection: Connection) -> None:
        """Bind the index listing Step."""
        self.complete = _CompleteIndexListing()
        self.list_indices = new_list_indices_step(
            step_type="ListAlgoliaExampleIndices",
            step_input_type=ListIndicesInput,
            annotations={
                "groupId": "algolia",
                "groupLabel": "Algolia",
                "explanation": "List a page of Algolia indices.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable index listing Flow identity."""
        return "AlgoliaIndexListing"

    def get_steps(self) -> dex.StepList[ListIndicesInput]:
        """Register the index listing and completion Steps."""
        return dex.StepList.start_step(self.list_indices).other_steps(self.complete)


class RecordMaintenanceFlow(dex.Flow[RecordMaintenanceRequest]):
    """Look up, update, and then queue deletion of a disposable record."""

    def __init__(self, connection: Connection) -> None:
        """Bind the record operations to the static Algolia connection."""
        self.start = _StartMaintenance()
        self.found = _RecordFound()
        self.updated = _UpdateQueued()
        self.complete = _DeletionQueued()
        self.get_record = new_get_object_step(
            step_type="GetAlgoliaExampleRecord",
            step_input_type=ObjectInput,
            annotations={
                "groupId": "algolia",
                "groupLabel": "Algolia",
                "explanation": "Confirm the disposable record exists before requesting an update.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self.found,
        )
        self.update = new_partial_update_object_step(
            step_type="UpdateAlgoliaExampleRecord",
            step_input_type=RecordMaintenanceRequest,
            annotations={
                "groupId": "algolia",
                "groupLabel": "Algolia",
                "explanation": "Set absolute attributes on the disposable record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_to_partial_update_input,
            updated=self.updated,
        )
        self.delete = new_delete_object_step(
            step_type="DeleteAlgoliaExampleRecord",
            step_input_type=ObjectInput,
            annotations={
                "groupId": "algolia",
                "groupLabel": "Algolia",
                "explanation": "Request deletion of the same disposable record.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable maintenance Flow identity."""
        return "AlgoliaTestRecordMaintenance"

    def get_steps(self) -> dex.StepList[RecordMaintenanceRequest]:
        """Register the lookup, update, and deletion paths."""
        return dex.StepList.start_step(self.start).other_steps(
            self.get_record, self.found, self.update, self.updated, self.delete, self.complete
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Register the original record target and attributes."""
        return dex.PersistenceSchema.of(_MAINTENANCE_REQUEST)
