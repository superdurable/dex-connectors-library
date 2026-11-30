# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import dex
from dex_connectors.sdk import (
    QueryResult,
    QueryStep,
    QueryStepConfig,
    StepAnnotations,
)

from ..connection import Connection
from ..models import CurrencyExchangeRateOutput, CurrencyPairInput, DailySeriesOutput, GlobalQuoteOutput, MarketMoversInput, MarketMoversOutput, MarketStatusInput, MarketStatusOutput, StockInput, SymbolSearchInput, SymbolSearchOutput

StepInput = TypeVar("StepInput")

def new_get_global_quote_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], StockInput],
    found: dex.StepTarget[QueryResult[GlobalQuoteOutput]],
    not_found: dex.StepTarget[QueryResult[GlobalQuoteOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[GlobalQuoteOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[GlobalQuoteOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[GlobalQuoteOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[GlobalQuoteOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, StockInput, GlobalQuoteOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Alpha Vantage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Alpha Vantage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Alpha Vantage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_global_quote"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_global_quote_step, '__module__', 'dex_connectors.alphavantage.steps')

def new_get_time_series_daily_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], StockInput],
    found: dex.StepTarget[QueryResult[DailySeriesOutput]],
    not_found: dex.StepTarget[QueryResult[DailySeriesOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[DailySeriesOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[DailySeriesOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[DailySeriesOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[DailySeriesOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, StockInput, DailySeriesOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Alpha Vantage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Alpha Vantage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Alpha Vantage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_time_series_daily"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_time_series_daily_step, '__module__', 'dex_connectors.alphavantage.steps')

def new_search_symbols_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], SymbolSearchInput],
    found: dex.StepTarget[QueryResult[SymbolSearchOutput]],
    provider_rejected: dex.StepTarget[QueryResult[SymbolSearchOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[SymbolSearchOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[SymbolSearchOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[SymbolSearchOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, SymbolSearchInput, SymbolSearchOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Alpha Vantage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Alpha Vantage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Alpha Vantage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "search_symbols"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_search_symbols_step, '__module__', 'dex_connectors.alphavantage.steps')

def new_get_currency_exchange_rate_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], CurrencyPairInput],
    found: dex.StepTarget[QueryResult[CurrencyExchangeRateOutput]],
    not_found: dex.StepTarget[QueryResult[CurrencyExchangeRateOutput]] | None = None,
    provider_rejected: dex.StepTarget[QueryResult[CurrencyExchangeRateOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[CurrencyExchangeRateOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[CurrencyExchangeRateOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[CurrencyExchangeRateOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, CurrencyPairInput, CurrencyExchangeRateOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Alpha Vantage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Alpha Vantage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Alpha Vantage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if not_found is not None:
        branches["notFound"] = not_found
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_currency_exchange_rate"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_currency_exchange_rate_step, '__module__', 'dex_connectors.alphavantage.steps')

def new_get_market_status_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], MarketStatusInput],
    found: dex.StepTarget[QueryResult[MarketStatusOutput]],
    provider_rejected: dex.StepTarget[QueryResult[MarketStatusOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[MarketStatusOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[MarketStatusOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[MarketStatusOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, MarketStatusInput, MarketStatusOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Alpha Vantage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Alpha Vantage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Alpha Vantage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_market_status"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_market_status_step, '__module__', 'dex_connectors.alphavantage.steps')

def new_get_top_gainers_losers_step(
    *,
    step_type: str,
    step_input_type: type[StepInput],
    annotations: StepAnnotations | Mapping[str, str],
    connection: Connection,
    connection_name: str,
    map_to_operation_input: Callable[[StepInput], MarketMoversInput],
    found: dex.StepTarget[QueryResult[MarketMoversOutput]],
    provider_rejected: dex.StepTarget[QueryResult[MarketMoversOutput]] | None = None,
    invalid_response: dex.StepTarget[QueryResult[MarketMoversOutput]] | None = None,
    defect: dex.StepTarget[QueryResult[MarketMoversOutput]] | None = None,
    result_attribute: dex.Attribute[QueryResult[MarketMoversOutput]] | None = None,
    step_options_override: dex.StepOptions | None = None,
) -> QueryStep[StepInput, MarketMoversInput, MarketMoversOutput]:
    if connection is None or connection.reference.name != connection_name:
        raise ValueError("Alpha Vantage Step connection name must match its connection reference")
    if isinstance(annotations, StepAnnotations):
        step_annotations = annotations
    else:
        if not isinstance(annotations, Mapping) or set(annotations) != {"groupId", "groupLabel", "explanation"}:
            raise ValueError("Alpha Vantage Step annotations require groupId, groupLabel, and explanation")
        if any(not isinstance(value, str) for value in annotations.values()):
            raise ValueError("Alpha Vantage Step annotations must be strings")
        step_annotations = StepAnnotations(annotations["groupId"], annotations["groupLabel"], annotations["explanation"])
    branches = {
        "found": found,
    }
    if provider_rejected is not None:
        branches["providerRejected"] = provider_rejected
    if invalid_response is not None:
        branches["invalidResponse"] = invalid_response
    if defect is not None:
        branches["defect"] = defect
    return QueryStep(
        QueryStepConfig(
            step_type=step_type,
            step_input_type=step_input_type,
            annotations=step_annotations,
            operation=_bound_operation(connection, "get_top_gainers_losers"),
            connection=connection.reference,
            map_to_operation_input=map_to_operation_input,
            branches=branches,
            result_attribute=result_attribute,
            step_options_override=step_options_override,
        )
    )

setattr(new_get_top_gainers_losers_step, '__module__', 'dex_connectors.alphavantage.steps')


def _bound_operation(connection: Connection, operation_name: str) -> Any:
    source = getattr(connection, operation_name, None)
    if source is None:
        source = getattr(getattr(connection, "operations", None), operation_name, None)
    if source is None:
        raise ValueError(f"connection operation {operation_name} is missing")
    return source() if callable(source) else source
