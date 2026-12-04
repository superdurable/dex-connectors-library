# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read compact daily prices for the requested ticker."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.alphavantage import (
    Connection,
    DailySeriesOutput,
    StockInput,
    new_get_time_series_daily_step,
)

FLOW_TYPE = "AlphaVantageGetTimeSeriesDailyPython"
CONNECTION_NAME = "alphavantage"
_OPERATION_STEP_TYPE = "CallGetTimeSeriesDaily"
_OUTCOME = dex.Attribute("alphavantage-get-time-series-daily-outcome", DailySeriesOutput)


@dataclass(frozen=True, slots=True)
class GetTimeSeriesDailyRequest:
    """Read compact daily prices for the requested ticker."""

    symbol: str


def map_to_operation_input(request: GetTimeSeriesDailyRequest) -> StockInput:
    """Map the application request to this Query."""
    return StockInput(request.symbol)


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Read compact daily prices for the requested ticker."
class _StartRequest(dex.Step[GetTimeSeriesDailyRequest]):
    def get_step_type(self) -> str:
        return "StartGetTimeSeriesDaily"

    def execute(self, context: dex.Context, input: GetTimeSeriesDailyRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetTimeSeriesDaily"), input)


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Record the selected provider result and complete the Flow."
class _CompleteResult(dex.Step[QueryResult[DailySeriesOutput]]):
    def get_step_type(self) -> str:
        return "CompleteGetTimeSeriesDaily"

    def execute(self, context: dex.Context, input: QueryResult[DailySeriesOutput]) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetTimeSeriesDailyFlow(dex.Flow[GetTimeSeriesDailyRequest]):
    """Read compact daily prices for the requested ticker."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("demo requires the static alphavantage connection")
        self._start = _StartRequest()
        self._complete = _CompleteResult()
        self._read = new_get_time_series_daily_step(
            step_type=_OPERATION_STEP_TYPE,
            step_input_type=GetTimeSeriesDailyRequest,
            annotations={
                "groupId": "provider",
                "groupLabel": "Alpha Vantage",
                "explanation": "Read compact daily prices for the requested ticker.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "AlphaVantageGetTimeSeriesDailyPython"

    def get_steps(self) -> dex.StepList[GetTimeSeriesDailyRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._read, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_OUTCOME)
