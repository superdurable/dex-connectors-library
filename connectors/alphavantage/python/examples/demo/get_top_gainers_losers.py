# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read the US gainers, losers, and most actively traded tickers."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.alphavantage import (
    Connection,
    MarketMoversInput,
    MarketMoversOutput,
    new_get_top_gainers_losers_step,
)

FLOW_TYPE = "AlphaVantageGetTopGainersLosersPython"
CONNECTION_NAME = "alphavantage"
_OPERATION_STEP_TYPE = "CallGetTopGainersLosers"
_OUTCOME = dex.Attribute("alphavantage-get-top-gainers-losers-outcome", MarketMoversOutput)


@dataclass(frozen=True, slots=True)
class GetTopGainersLosersRequest:
    """Read the US gainers, losers, and most actively traded tickers."""

    limit: int = 0


def map_to_operation_input(request: GetTopGainersLosersRequest) -> MarketMoversInput:
    """Map the application request to this Query."""
    return MarketMoversInput(request.limit)


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Read the US gainers, losers, and most actively traded tickers."
class _StartRequest(dex.Step[GetTopGainersLosersRequest]):
    def get_step_type(self) -> str:
        return "StartGetTopGainersLosers"

    def execute(self, context: dex.Context, input: GetTopGainersLosersRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetTopGainersLosers"), input)


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Record the selected provider result and complete the Flow."
class _CompleteResult(dex.Step[QueryResult[MarketMoversOutput]]):
    def get_step_type(self) -> str:
        return "CompleteGetTopGainersLosers"

    def execute(self, context: dex.Context, input: QueryResult[MarketMoversOutput]) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetTopGainersLosersFlow(dex.Flow[GetTopGainersLosersRequest]):
    """Read the US gainers, losers, and most actively traded tickers."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("demo requires the static alphavantage connection")
        self._start = _StartRequest()
        self._complete = _CompleteResult()
        self._read = new_get_top_gainers_losers_step(
            step_type=_OPERATION_STEP_TYPE,
            step_input_type=GetTopGainersLosersRequest,
            annotations={
                "groupId": "provider",
                "groupLabel": "Alpha Vantage",
                "explanation": "Read the US gainers, losers, and most actively traded tickers.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "AlphaVantageGetTopGainersLosersPython"

    def get_steps(self) -> dex.StepList[GetTopGainersLosersRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._read, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_OUTCOME)
