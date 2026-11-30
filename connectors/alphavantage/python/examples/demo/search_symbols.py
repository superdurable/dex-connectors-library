# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Find matching ticker symbols by keyword."""

from dataclasses import dataclass

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.alphavantage import (
    Connection,
    SymbolSearchInput,
    SymbolSearchOutput,
    new_search_symbols_step,
)

FLOW_TYPE = "AlphaVantageSearchSymbolsPython"
CONNECTION_NAME = "alphavantage"
_OPERATION_STEP_TYPE = "CallSearchSymbols"
_OUTCOME = dex.Attribute("alphavantage-search-symbols-outcome", SymbolSearchOutput)


@dataclass(frozen=True, slots=True)
class SearchSymbolsRequest:
    """Find matching ticker symbols by keyword."""

    keywords: str


def map_to_operation_input(request: SearchSymbolsRequest) -> SymbolSearchInput:
    """Map the application request to this Query."""
    return SymbolSearchInput(request.keywords)


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Find matching ticker symbols by keyword."
class _StartRequest(dex.Step[SearchSymbolsRequest]):
    def get_step_type(self) -> str:
        return "StartSearchSymbols"

    def execute(self, context: dex.Context, input: SearchSymbolsRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallSearchSymbols"), input)


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Record the selected provider result and complete the Flow."
class _CompleteResult(dex.Step[QueryResult[SymbolSearchOutput]]):
    def get_step_type(self) -> str:
        return "CompleteSearchSymbols"

    def execute(self, context: dex.Context, input: QueryResult[SymbolSearchOutput]) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class SearchSymbolsFlow(dex.Flow[SearchSymbolsRequest]):
    """Find matching ticker symbols by keyword."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("demo requires the static alphavantage connection")
        self._start = _StartRequest()
        self._complete = _CompleteResult()
        self._read = new_search_symbols_step(
            step_type=_OPERATION_STEP_TYPE,
            step_input_type=SearchSymbolsRequest,
            annotations={
                "groupId": "provider",
                "groupLabel": "Alpha Vantage",
                "explanation": "Find matching ticker symbols by keyword.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "AlphaVantageSearchSymbolsPython"

    def get_steps(self) -> dex.StepList[SearchSymbolsRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._read, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_OUTCOME)
