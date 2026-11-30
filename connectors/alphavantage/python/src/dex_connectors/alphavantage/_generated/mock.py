# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CurrencyExchangeRateOutput, CurrencyPairInput, DailyPrice, DailySeriesOutput, GlobalQuoteOutput, MarketMover, MarketMoversInput, MarketMoversOutput, MarketStatusInput, MarketStatusOutput, StockInput, SymbolMatch, SymbolSearchInput, SymbolSearchOutput, TradingMarket
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_CURRENCY_EXCHANGE_RATE_DEFINITION, GET_GLOBAL_QUOTE_DEFINITION, GET_MARKET_STATUS_DEFINITION, GET_TIME_SERIES_DAILY_DEFINITION, GET_TOP_GAINERS_LOSERS_DEFINITION, INVALID_RESPONSE, NOT_FOUND, PROVIDER_REJECTED, SEARCH_SYMBOLS_DEFINITION

def get_global_quote_found(value: GlobalQuoteOutput, failure: Failure | None = None) -> Case[GlobalQuoteOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_global_quote_found, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_global_quote_not_found(value: GlobalQuoteOutput, failure: Failure | None = None) -> Case[GlobalQuoteOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_global_quote_not_found, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_global_quote_provider_rejected(value: GlobalQuoteOutput, failure: Failure | None = None) -> Case[GlobalQuoteOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_global_quote_provider_rejected, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_global_quote_invalid_response(value: GlobalQuoteOutput, failure: Failure | None = None) -> Case[GlobalQuoteOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_global_quote_invalid_response, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_global_quote_defect(value: GlobalQuoteOutput, failure: Failure | None = None) -> Case[GlobalQuoteOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_global_quote_defect, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_global_quote_retry(failure: Failure, after_seconds: float = 0) -> Case[GlobalQuoteOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_global_quote_retry, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_global_quote_found_default() -> Case[GlobalQuoteOutput]:
    return Case.branch_result(FOUND, GlobalQuoteOutput(symbol='IBM', price='255.25', latest_trading_day='2026-10-28'))

setattr(get_global_quote_found_default, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_time_series_daily_found(value: DailySeriesOutput, failure: Failure | None = None) -> Case[DailySeriesOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_time_series_daily_found, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_time_series_daily_not_found(value: DailySeriesOutput, failure: Failure | None = None) -> Case[DailySeriesOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_time_series_daily_not_found, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_time_series_daily_provider_rejected(value: DailySeriesOutput, failure: Failure | None = None) -> Case[DailySeriesOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_time_series_daily_provider_rejected, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_time_series_daily_invalid_response(value: DailySeriesOutput, failure: Failure | None = None) -> Case[DailySeriesOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_time_series_daily_invalid_response, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_time_series_daily_defect(value: DailySeriesOutput, failure: Failure | None = None) -> Case[DailySeriesOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_time_series_daily_defect, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_time_series_daily_retry(failure: Failure, after_seconds: float = 0) -> Case[DailySeriesOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_time_series_daily_retry, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_time_series_daily_found_default() -> Case[DailySeriesOutput]:
    return Case.branch_result(FOUND, DailySeriesOutput(symbol='IBM', days=(DailyPrice(date='2026-10-28', open='254.00', high='256.00', low='253.00', close='255.25', volume='1200000'),)))

setattr(get_time_series_daily_found_default, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def search_symbols_found(value: SymbolSearchOutput, failure: Failure | None = None) -> Case[SymbolSearchOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(search_symbols_found, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def search_symbols_provider_rejected(value: SymbolSearchOutput, failure: Failure | None = None) -> Case[SymbolSearchOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_symbols_provider_rejected, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def search_symbols_invalid_response(value: SymbolSearchOutput, failure: Failure | None = None) -> Case[SymbolSearchOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_symbols_invalid_response, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def search_symbols_defect(value: SymbolSearchOutput, failure: Failure | None = None) -> Case[SymbolSearchOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_symbols_defect, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def search_symbols_retry(failure: Failure, after_seconds: float = 0) -> Case[SymbolSearchOutput]:
    return Case.retry(failure, after_seconds)

setattr(search_symbols_retry, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def search_symbols_found_default() -> Case[SymbolSearchOutput]:
    return Case.branch_result(FOUND, SymbolSearchOutput(matches=(SymbolMatch(symbol='IBM', name='International Business Machines', region='United States'),)))

setattr(search_symbols_found_default, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_currency_exchange_rate_found(value: CurrencyExchangeRateOutput, failure: Failure | None = None) -> Case[CurrencyExchangeRateOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_currency_exchange_rate_found, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_currency_exchange_rate_not_found(value: CurrencyExchangeRateOutput, failure: Failure | None = None) -> Case[CurrencyExchangeRateOutput]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_currency_exchange_rate_not_found, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_currency_exchange_rate_provider_rejected(value: CurrencyExchangeRateOutput, failure: Failure | None = None) -> Case[CurrencyExchangeRateOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_currency_exchange_rate_provider_rejected, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_currency_exchange_rate_invalid_response(value: CurrencyExchangeRateOutput, failure: Failure | None = None) -> Case[CurrencyExchangeRateOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_currency_exchange_rate_invalid_response, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_currency_exchange_rate_defect(value: CurrencyExchangeRateOutput, failure: Failure | None = None) -> Case[CurrencyExchangeRateOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_currency_exchange_rate_defect, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_currency_exchange_rate_retry(failure: Failure, after_seconds: float = 0) -> Case[CurrencyExchangeRateOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_currency_exchange_rate_retry, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_currency_exchange_rate_found_default() -> Case[CurrencyExchangeRateOutput]:
    return Case.branch_result(FOUND, CurrencyExchangeRateOutput(from_currency='USD', to_currency='JPY', rate='159.17723289', last_refreshed='2026-11-17 04:29:14'))

setattr(get_currency_exchange_rate_found_default, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_market_status_found(value: MarketStatusOutput, failure: Failure | None = None) -> Case[MarketStatusOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_market_status_found, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_market_status_provider_rejected(value: MarketStatusOutput, failure: Failure | None = None) -> Case[MarketStatusOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_market_status_provider_rejected, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_market_status_invalid_response(value: MarketStatusOutput, failure: Failure | None = None) -> Case[MarketStatusOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_market_status_invalid_response, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_market_status_defect(value: MarketStatusOutput, failure: Failure | None = None) -> Case[MarketStatusOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_market_status_defect, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_market_status_retry(failure: Failure, after_seconds: float = 0) -> Case[MarketStatusOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_market_status_retry, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_market_status_found_default() -> Case[MarketStatusOutput]:
    return Case.branch_result(FOUND, MarketStatusOutput(markets=(TradingMarket(market_type='Equity', region='United States', primary_exchanges='NYSE', current_status='closed'),)))

setattr(get_market_status_found_default, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_top_gainers_losers_found(value: MarketMoversOutput, failure: Failure | None = None) -> Case[MarketMoversOutput]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_top_gainers_losers_found, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_top_gainers_losers_provider_rejected(value: MarketMoversOutput, failure: Failure | None = None) -> Case[MarketMoversOutput]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_top_gainers_losers_provider_rejected, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_top_gainers_losers_invalid_response(value: MarketMoversOutput, failure: Failure | None = None) -> Case[MarketMoversOutput]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_top_gainers_losers_invalid_response, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_top_gainers_losers_defect(value: MarketMoversOutput, failure: Failure | None = None) -> Case[MarketMoversOutput]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_top_gainers_losers_defect, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_top_gainers_losers_retry(failure: Failure, after_seconds: float = 0) -> Case[MarketMoversOutput]:
    return Case.retry(failure, after_seconds)

setattr(get_top_gainers_losers_retry, '__module__', "dex_connectors.alphavantage.alphavantagemock")

def get_top_gainers_losers_found_default() -> Case[MarketMoversOutput]:
    return Case.branch_result(FOUND, MarketMoversOutput(last_updated='2026-11-16 16:16:00 US/Eastern', top_gainers=(MarketMover(ticker='IBM', price='255.25'),), top_losers=(MarketMover(ticker='XYZ', price='2.15'),), most_actively_traded=(MarketMover(ticker='ABC', price='9.11'),)))

setattr(get_top_gainers_losers_found_default, '__module__', "dex_connectors.alphavantage.alphavantagemock")


class Mock:

    def __init__(self, connection_name: str = "alphavantage") -> None:
        self.get_global_quote_script: Query[StockInput, GlobalQuoteOutput] = Query(GET_GLOBAL_QUOTE_DEFINITION)
        self.get_global_quote_script.default(get_global_quote_found_default())
        self.get_time_series_daily_script: Query[StockInput, DailySeriesOutput] = Query(GET_TIME_SERIES_DAILY_DEFINITION)
        self.get_time_series_daily_script.default(get_time_series_daily_found_default())
        self.search_symbols_script: Query[SymbolSearchInput, SymbolSearchOutput] = Query(SEARCH_SYMBOLS_DEFINITION)
        self.search_symbols_script.default(search_symbols_found_default())
        self.get_currency_exchange_rate_script: Query[CurrencyPairInput, CurrencyExchangeRateOutput] = Query(GET_CURRENCY_EXCHANGE_RATE_DEFINITION)
        self.get_currency_exchange_rate_script.default(get_currency_exchange_rate_found_default())
        self.get_market_status_script: Query[MarketStatusInput, MarketStatusOutput] = Query(GET_MARKET_STATUS_DEFINITION)
        self.get_market_status_script.default(get_market_status_found_default())
        self.get_top_gainers_losers_script: Query[MarketMoversInput, MarketMoversOutput] = Query(GET_TOP_GAINERS_LOSERS_DEFINITION)
        self.get_top_gainers_losers_script.default(get_top_gainers_losers_found_default())
        self._connection = new_connection_with_operations(
            get_global_quote=self.get_global_quote_script,
            get_time_series_daily=self.get_time_series_daily_script,
            search_symbols=self.search_symbols_script,
            get_currency_exchange_rate=self.get_currency_exchange_rate_script,
            get_market_status=self.get_market_status_script,
            get_top_gainers_losers=self.get_top_gainers_losers_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.alphavantage.alphavantagemock")

__all__ = [
    "Mock",
    "get_global_quote_found",
    "get_global_quote_not_found",
    "get_global_quote_provider_rejected",
    "get_global_quote_invalid_response",
    "get_global_quote_defect",
    "get_global_quote_retry",
    "get_global_quote_found_default",
    "get_time_series_daily_found",
    "get_time_series_daily_not_found",
    "get_time_series_daily_provider_rejected",
    "get_time_series_daily_invalid_response",
    "get_time_series_daily_defect",
    "get_time_series_daily_retry",
    "get_time_series_daily_found_default",
    "search_symbols_found",
    "search_symbols_provider_rejected",
    "search_symbols_invalid_response",
    "search_symbols_defect",
    "search_symbols_retry",
    "search_symbols_found_default",
    "get_currency_exchange_rate_found",
    "get_currency_exchange_rate_not_found",
    "get_currency_exchange_rate_provider_rejected",
    "get_currency_exchange_rate_invalid_response",
    "get_currency_exchange_rate_defect",
    "get_currency_exchange_rate_retry",
    "get_currency_exchange_rate_found_default",
    "get_market_status_found",
    "get_market_status_provider_rejected",
    "get_market_status_invalid_response",
    "get_market_status_defect",
    "get_market_status_retry",
    "get_market_status_found_default",
    "get_top_gainers_losers_found",
    "get_top_gainers_losers_provider_rejected",
    "get_top_gainers_losers_invalid_response",
    "get_top_gainers_losers_defect",
    "get_top_gainers_losers_retry",
    "get_top_gainers_losers_found_default",
]
