# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one row or insert, update, and remove a test row."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.supabase import (
    Connection,
    CreateRowInput,
    CreateRowOutput,
    DeleteRowInput,
    DeleteRowOutput,
    GetRowInput,
    GetRowOutput,
    UpdateRowInput,
    UpdateRowOutput,
    new_create_row_step,
    new_delete_row_step,
    new_get_row_step,
    new_update_row_step,
)

CONNECTION_NAME = "supabase"


@dataclass(frozen=True, slots=True)
class RowLifecycleRequest:
    """A test table, unused unique key, and replacement name."""

    table: str
    unique_value: str = field(metadata={"dex_json_name": "uniqueValue"})
    updated_name: str = field(metadata={"dex_json_name": "updatedName"})


_REQUEST = dex.Attribute("supabase-test-row-request", RowLifecycleRequest)


# dex:group group-id:supabase-row group-label:"Supabase Row"
# dex:explanation text:"Return the selected row."
class _Listed(dex.Step[QueryResult[GetRowOutput]]):
    def execute(self, context: dex.Context, input: QueryResult[GetRowOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


# dex:group group-id:supabase-row group-label:"Supabase Row"
# dex:explanation text:"Persist the unique key before inserting the disposable row."
class _StartLifecycle(dex.Step[RowLifecycleRequest]):
    def execute(self, context: dex.Context, input: RowLifecycleRequest) -> dex.StepDecision:
        _REQUEST.set(context, input)
        return dex.go_to(dex.StepRef("CreateSupabaseTestRow"), input)


# dex:group group-id:supabase-row group-label:"Supabase Row"
# dex:explanation text:"Update the inserted row by its original unique key."
class _Created(dex.Step[MutationResult[CreateRowOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[CreateRowOutput]) -> dex.StepDecision:
        request = _REQUEST.get(context)
        return dex.go_to(
            dex.StepRef("UpdateSupabaseTestRow"),
            UpdateRowInput(
                request.table, "external_key", request.unique_value, {"name": request.updated_name}
            ),
        )


# dex:group group-id:supabase-row group-label:"Supabase Row"
# dex:explanation text:"Remove the disposable row by that same key."
class _Updated(dex.Step[MutationResult[UpdateRowOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[UpdateRowOutput]) -> dex.StepDecision:
        request = _REQUEST.get(context)
        return dex.go_to(
            dex.StepRef("DeleteSupabaseTestRow"),
            DeleteRowInput(request.table, "external_key", request.unique_value),
        )


# dex:group group-id:supabase-row group-label:"Supabase Row"
# dex:explanation text:"Return the deleted row representation."
class _Deleted(dex.Step[MutationResult[DeleteRowOutput]]):
    def execute(self, context: dex.Context, input: MutationResult[DeleteRowOutput]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


def _create_input(request: RowLifecycleRequest) -> CreateRowInput:
    return CreateRowInput(
        request.table,
        "external_key",
        request.unique_value,
        {"external_key": request.unique_value, "name": "Dex demo"},
    )


class RowLookupFlow(dex.Flow[GetRowInput]):
    """Look up a row through the static Supabase connection."""

    def __init__(self, connection: Connection) -> None:
        """Bind a page lookup to this connection."""
        self.complete = _Listed()
        self.get_row = new_get_row_step(
            step_type="LookupSupabaseRow",
            step_input_type=GetRowInput,
            annotations={
                "groupId": "supabase-row",
                "groupLabel": "Supabase Row",
                "explanation": "Look up one row by its equality filter.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable lookup Flow identity."""
        return "SupabaseRowLookupPython"

    def get_steps(self) -> dex.StepList[GetRowInput]:
        """Register lookup and completion."""
        return dex.StepList.start_step(self.get_row).other_steps(self.complete)


class RowLifecycleFlow(dex.Flow[RowLifecycleRequest]):
    """Insert, update, and remove one disposable row."""

    def __init__(self, connection: Connection) -> None:
        """Bind the three Row mutations to the static connection."""
        self.start = _StartLifecycle()
        self.created = _Created()
        self.updated = _Updated()
        self.deleted = _Deleted()
        self.create = new_create_row_step(
            step_type="CreateSupabaseTestRow",
            step_input_type=RowLifecycleRequest,
            annotations={
                "groupId": "supabase-row",
                "groupLabel": "Supabase Row",
                "explanation": "Insert a disposable row with a unique external key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=_create_input,
            created=self.created,
        )
        self.update = new_update_row_step(
            step_type="UpdateSupabaseTestRow",
            step_input_type=UpdateRowInput,
            annotations={
                "groupId": "supabase-row",
                "groupLabel": "Supabase Row",
                "explanation": "Replace the name on the inserted row.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self.updated,
        )
        self.delete = new_delete_row_step(
            step_type="DeleteSupabaseTestRow",
            step_input_type=DeleteRowInput,
            annotations={
                "groupId": "supabase-row",
                "groupLabel": "Supabase Row",
                "explanation": "Delete the disposable row by its unique key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self.deleted,
        )

    def get_flow_type(self) -> str:
        """Return the stable lifecycle Flow identity."""
        return "SupabaseTestRowLifecyclePython"

    def get_steps(self) -> dex.StepList[RowLifecycleRequest]:
        """Register the create, update, and delete Steps."""
        return dex.StepList.start_step(self.start).other_steps(
            self.create, self.created, self.update, self.updated, self.delete, self.deleted
        )

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Register the request used by the filtered update and delete."""
        return dex.PersistenceSchema.of(_REQUEST)
