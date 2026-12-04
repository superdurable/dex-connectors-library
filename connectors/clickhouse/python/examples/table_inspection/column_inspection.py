# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable ClickHouse column inspection Flow using listColumns."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.clickhouse import (
    ColumnsPage,
    Connection,
    ListColumnsInput,
    new_list_columns_step,
)

FLOW_TYPE = "ClickHouseColumnInspectionPython"
CONNECTION_NAME = "clickhouse"
_CALL_STEP_TYPE = "CallListColumns"
_RESULT = dex.Attribute("clickhouse-list_columns", ColumnsPage)


def map_to_operation_input(request: ListColumnsInput) -> ListColumnsInput:
    """Send the request unchanged."""
    return request


# dex:group group-id:clickhouse group-label:"ClickHouse"
# dex:explanation text:"Start the ClickHouse request."
class _StartListColumns(dex.Step[ListColumnsInput]):
    def get_step_type(self) -> str:
        return "StartListColumns"

    def execute(self, context: dex.Context, input: ListColumnsInput) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallListColumns"), input)


# dex:group group-id:clickhouse group-label:"ClickHouse"
# dex:explanation text:"Record the provider result and complete the Flow."
class _CompleteListColumns(dex.Step[QueryResult[ColumnsPage]]):
    def get_step_type(self) -> str:
        return "CompleteListColumns"

    def execute(self, context: dex.Context, input: QueryResult[ColumnsPage]) -> dex.StepDecision:
        _RESULT.set(context, input.value)
        return dex.graceful_complete(input.value)


class ColumnInspectionFlow(dex.Flow[ListColumnsInput]):
    """Read column names and types through the static clickhouse connection."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("column inspection requires the static clickhouse connection")
        self._start = _StartListColumns()
        self._complete = _CompleteListColumns()
        self._call = new_list_columns_step(
            step_type=_CALL_STEP_TYPE,
            step_input_type=ListColumnsInput,
            annotations={
                "groupId": "clickhouse",
                "groupLabel": "ClickHouse",
                "explanation": "Read column names and types from the connected ClickHouse account.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            listed=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "ClickHouseColumnInspectionPython"

    def get_steps(self) -> dex.StepList[ListColumnsInput]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._call, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_RESULT)
