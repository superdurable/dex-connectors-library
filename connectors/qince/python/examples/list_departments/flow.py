# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Qince listDepartments Flow."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.qince import (
    Connection,
    ListDepartmentsInput,
    ListDepartmentsOutput,
    new_list_departments_step,
)

CONNECTION_NAME = "qince"
_RESULT = dex.Attribute("qince-result", ListDepartmentsOutput)


@dataclass(frozen=True)
class DepartmentDirectoryRequest:
    """Request the organization directory bound to the Worker's static connection."""


def map_to_operation_input(request: DepartmentDirectoryRequest) -> ListDepartmentsInput:
    """Build the empty OpenAPI department query."""
    return ListDepartmentsInput()


# dex:group group-id:qince group-label:"Qince"
# dex:explanation text:"Start the Qince query."
class _StartQuery(dex.Step[DepartmentDirectoryRequest]):
    def execute(self, context: dex.Context, input: DepartmentDirectoryRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallProvider"), input)


# dex:group group-id:qince group-label:"Qince"
# dex:explanation text:"Persist the provider result before completion."
class _CompleteQuery(dex.Step[QueryResult[ListDepartmentsOutput]]):
    def execute(self, context: dex.Context, input: QueryResult[ListDepartmentsOutput]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ListDepartmentsFlow(dex.Flow[DepartmentDirectoryRequest]):
    """Run one Qince query through the static connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("Qince Flow requires its static connection")
        self._start = _StartQuery()
        self._complete = _CompleteQuery()
        self._call = new_list_departments_step(
            step_type="CallProvider",
            step_input_type=DepartmentDirectoryRequest,
            annotations={
                "groupId": "qince",
                "groupLabel": "Qince",
                "explanation": "Run Qince listDepartments.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return this example's stable Flow identity."""
        return "ListDepartmentsQince"

    def get_steps(self) -> dex.StepList[DepartmentDirectoryRequest]:
        """Register the provider and persistence Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the filtered provider result."""
        return dex.PersistenceSchema.of(_RESULT)
