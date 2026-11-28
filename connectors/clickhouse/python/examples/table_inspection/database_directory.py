# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable ClickHouse database directory Flow using listDatabases."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.clickhouse import (
    Connection,
    DatabasesPage,
    ListDatabasesInput,
    new_list_databases_step,
)

FLOW_TYPE = "ClickHouseDatabaseDirectoryPython"
CONNECTION_NAME = "clickhouse"
_CALL_STEP_TYPE = "CallListDatabases"
_RESULT = dex.Attribute("clickhouse-list_databases", DatabasesPage)


def map_to_operation_input(request: ListDatabasesInput) -> ListDatabasesInput:
    """Send the request unchanged."""
    return request


# dex:group group-id:clickhouse group-label:"ClickHouse"
# dex:explanation text:"Start the ClickHouse request."
class _StartListDatabases(dex.Step[ListDatabasesInput]):
    def get_step_type(self) -> str:
        return "StartListDatabases"

    def execute(self, context: dex.Context, input: ListDatabasesInput) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListDatabases"), input)


# dex:group group-id:clickhouse group-label:"ClickHouse"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteListDatabases(dex.Step[QueryResult[DatabasesPage]]):
    def get_step_type(self) -> str:
        return "CompleteListDatabases"

    def execute(self, context: dex.Context, input: QueryResult[DatabasesPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class DatabaseDirectoryFlow(dex.Flow[ListDatabasesInput]):
    """Read database names through the static clickhouse connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("database directory requires the static clickhouse connection")
        self._start = _StartListDatabases()
        self._complete = _CompleteListDatabases()
        self._call = new_list_databases_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=ListDatabasesInput,
            annotations={
                "groupId": "clickhouse",
                "groupLabel": "ClickHouse",
                "explanation": "Read database names from the connected ClickHouse account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "ClickHouseDatabaseDirectoryPython"

    def get_steps(self) -> dex.StepList[ListDatabasesInput]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
