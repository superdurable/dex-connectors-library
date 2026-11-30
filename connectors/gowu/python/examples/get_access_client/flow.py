# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read one Gowu response through a durable Dex Query Step."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.gowu import (
    AccessClientResult,
    Connection,
    GetAccessClientInput,
    new_get_access_client_step,
)

CONNECTION_NAME = "gowu"
_RESULT = dex.Attribute("gowu-query-result", AccessClientResult)


@dataclass(frozen=True)
class ApplicationRequest:
    """Read the application bound to this connection."""


def map_to_operation_input(input: GetAccessClientInput) -> GetAccessClientInput:
    """Pass the typed request into the provider Query."""
    return input


# dex:group group-id:query group-label:"Provider query"
# dex:explanation text:"Start the Gowu provider Query."
class _StartQuery(dex.Step[ApplicationRequest]):
    def get_step_type(self) -> str:
        return "StartGetAccessClientQuery"

    def execute(self, context: dex.Context, input: ApplicationRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("GetAccessClientQuery"), GetAccessClientInput())


# dex:group group-id:query group-label:"Provider query"
# dex:explanation text:"Persist the validated Gowu Query result."
class _CompleteQuery(dex.Step[QueryResult[AccessClientResult]]):
    def get_step_type(self) -> str:
        return "CompleteGetAccessClientQuery"

    def execute(self, context: dex.Context, input: QueryResult[AccessClientResult]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class GowuGetAccessClientFlow(dex.Flow[ApplicationRequest]):
    """Run the Gowu Query with the static named connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("Gowu Query requires its static connection")
        self._start = _StartQuery()
        self._complete = _CompleteQuery()
        self._query = new_get_access_client_step(
            step_type="GetAccessClientQuery",
            step_input_type=GetAccessClientInput,
            annotations={
                "groupId": "provider",
                "groupLabel": "Gowu",
                "explanation": "Call Gowu GetAccessClient using the configured credential.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity for Worker registration."""
        return "GowuGetAccessClient"

    def get_steps(self) -> dex.StepList[ApplicationRequest]:
        """Register the start, Query, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._query, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the Query output for later reads."""
        return dex.PersistenceSchema.of(_RESULT)
