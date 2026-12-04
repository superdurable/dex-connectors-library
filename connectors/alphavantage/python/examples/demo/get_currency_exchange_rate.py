# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Read the exchange rate for one currency pair."""

from dataclasses import dataclass, field

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.alphavantage import (
    Connection,
    CurrencyExchangeRateOutput,
    CurrencyPairInput,
    new_get_currency_exchange_rate_step,
)

FLOW_TYPE = "AlphaVantageGetCurrencyExchangeRatePython"
CONNECTION_NAME = "alphavantage"
_OPERATION_STEP_TYPE = "CallGetCurrencyExchangeRate"
_OUTCOME = dex.Attribute("alphavantage-get-currency-exchange-rate-outcome", CurrencyExchangeRateOutput)


@dataclass(frozen=True, slots=True)
class GetCurrencyExchangeRateRequest:
    """Read the exchange rate for one currency pair."""

    from_currency: str = field(metadata={"dex_json_name": "fromCurrency"})
    to_currency: str = field(metadata={"dex_json_name": "toCurrency"})


def map_to_operation_input(request: GetCurrencyExchangeRateRequest) -> CurrencyPairInput:
    """Map the application request to this Query."""
    return CurrencyPairInput(request.from_currency, request.to_currency)


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Read the exchange rate for one currency pair."
class _StartRequest(dex.Step[GetCurrencyExchangeRateRequest]):
    def get_step_type(self) -> str:
        return "StartGetCurrencyExchangeRate"

    def execute(self, context: dex.Context, input: GetCurrencyExchangeRateRequest) -> dex.StepDecision:
        return dex.go_to(dex.StepRef("CallGetCurrencyExchangeRate"), input)


# dex:group group-id:demo group-label:"Demo"
# dex:explanation text:"Record the selected provider result and complete the Flow."
class _CompleteResult(dex.Step[QueryResult[CurrencyExchangeRateOutput]]):
    def get_step_type(self) -> str:
        return "CompleteGetCurrencyExchangeRate"

    def execute(
        self, context: dex.Context, input: QueryResult[CurrencyExchangeRateOutput]
    ) -> dex.StepDecision:
        _OUTCOME.set(context, input.value)
        return dex.graceful_complete(input.value)


class GetCurrencyExchangeRateFlow(dex.Flow[GetCurrencyExchangeRateRequest]):
    """Read the exchange rate for one currency pair."""

    def __init__(self, connection: Connection) -> None:
        if connection.reference.name != CONNECTION_NAME:
            raise ValueError("demo requires the static alphavantage connection")
        self._start = _StartRequest()
        self._complete = _CompleteResult()
        self._read = new_get_currency_exchange_rate_step(
            step_type=_OPERATION_STEP_TYPE,
            step_input_type=GetCurrencyExchangeRateRequest,
            annotations={
                "groupId": "provider",
                "groupLabel": "Alpha Vantage",
                "explanation": "Read the exchange rate for one currency pair.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=map_to_operation_input,
            found=self._complete,
        )

    def get_flow_type(self) -> str:
        """Return the stable Flow identity used in Dex Web."""
        return "AlphaVantageGetCurrencyExchangeRatePython"

    def get_steps(self) -> dex.StepList[GetCurrencyExchangeRateRequest]:
        """Register the start, provider read, and completion Steps."""
        return dex.StepList.start_step(self._start).other_steps(self._read, self._complete)

    def get_persistence_schema(self) -> dex.PersistenceSchema:
        """Persist the provider result."""
        return dex.PersistenceSchema.of(_OUTCOME)
