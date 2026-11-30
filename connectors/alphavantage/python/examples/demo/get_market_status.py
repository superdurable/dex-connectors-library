# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read trading venue status, optionally filtered by region."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.alphavantage import (
    Connection,
    MarketStatusInput,
    MarketStatusOutput,
    new_get_market_status_step,
)

FLOW_TYPE = "AlphaVantageGetMarketStatusPython"
CONNECTION_NAME = "alphavantage"
_OPERATION_STEP_TYPE = "CallGetMarketStatus"
_OUTCOME = dex.Attribute("alphavantage-get-market-status-outcome", MarketStatusOutput)


@dataclass(frozen=True, slots=True)
class GetMarketStatusRequest:
    """Read trading venue status, optionally filtered by region."""

    region: str = ""


def map_to_operation_input(request: GetMarketStatusRequest) -> MarketStatusInput:
    """Map the application request to this Query."""
    return MarketStatusInput(request.region)


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Read trading venue status, optionally filtered by region."
class _StartRequest(dex.Step[GetMarketStatusRequest]):
    def get_step_type(self) -> str:
        return "StartGetMarketStatus"

    def execute(self, context: dex.Context, input: GetMarketStatusRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetMarketStatus"), input)


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Record the selected provider result and complete the Flow."
class _CompleteResult(dex.Step[QueryResult[MarketStatusOutput]]):
    def get_step_type(self) -> str:
        return "CompleteGetMarketStatus"

    def execute(self, context: dex.Context, input: QueryResult[MarketStatusOutput]) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetMarketStatusFlow(dex.Flow[GetMarketStatusRequest]):
    """Read trading venue status, optionally filtered by region."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("demo requires the static alphavantage connection")
        self._start = _StartRequest()
        self._complete = _CompleteResult()
        self._read = new_get_market_status_step(
            step_type=_OPERATION_STEP_TYPE,
            step_input_type=GetMarketStatusRequest,
            annotations={
                "groupId": "provider",
                "groupLabel": "Alpha Vantage",
                "explanation": "Read trading venue status, optionally filtered by region.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "AlphaVantageGetMarketStatusPython"

    def get_steps(self) -> dex.StepList[GetMarketStatusRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._read, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_OUTCOME)
