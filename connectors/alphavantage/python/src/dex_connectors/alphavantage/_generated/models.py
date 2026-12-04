# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# StockInput selects one equity symbol such as IBM.
@dataclass(frozen=True, slots=True)
class StockInput:
    # Symbol is the provider equity ticker; dots and hyphens support global symbols.
    symbol: str = ''


setattr(StockInput, '__module__', 'dex_connectors.alphavantage.models')


# GlobalQuoteOutput contains the latest provider quote for one equity.
@dataclass(frozen=True, slots=True)
class GlobalQuoteOutput:
    # Symbol is the provider's ticker.
    symbol: str = ''
    # Price is the decimal price string from Alpha Vantage.
    price: str = ''
    # LatestTradingDay is the quote's YYYY-MM-DD trading date.
    latest_trading_day: str = _dataclass_field(default='', metadata={'dex_json_name': 'latestTradingDay'})


setattr(GlobalQuoteOutput, '__module__', 'dex_connectors.alphavantage.models')


# DailyPrice is one raw daily OHLCV record.
@dataclass(frozen=True, slots=True)
class DailyPrice:
    # Date is the YYYY-MM-DD trading date.
    date: str = ''
    # Open is the raw opening price decimal string.
    open: str = ''
    # High is the raw daily high decimal string.
    high: str = ''
    # Low is the raw daily low decimal string.
    low: str = ''
    # Close is the raw closing price decimal string.
    close: str = ''
    # Volume is the traded share count string.
    volume: str = ''


setattr(DailyPrice, '__module__', 'dex_connectors.alphavantage.models')


# DailySeriesOutput contains up to the provider's compact 100 daily points.
@dataclass(frozen=True, slots=True)
class DailySeriesOutput:
    # Symbol is the requested equity ticker.
    symbol: str = ''
    # Days are newest first.
    days: tuple[DailyPrice, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'days', _replace_nil_slices(self.days, 1))


DailySeriesOutput.__annotations__['days'] = tuple[DailyPrice, ...] | None
DailySeriesOutput.__dataclass_fields__['days'].type = tuple[DailyPrice, ...] | None
setattr(DailySeriesOutput, '__module__', 'dex_connectors.alphavantage.models')


# SymbolSearchInput supplies company or ticker keywords to search.
@dataclass(frozen=True, slots=True)
class SymbolSearchInput:
    # Keywords is a nonblank company name or partial ticker.
    keywords: str = ''


setattr(SymbolSearchInput, '__module__', 'dex_connectors.alphavantage.models')


# SymbolMatch identifies a symbol returned by Alpha Vantage.
@dataclass(frozen=True, slots=True)
class SymbolMatch:
    # Symbol is the provider ticker.
    symbol: str = ''
    # Name is the company or fund name.
    name: str = ''
    # Region names the market region.
    region: str = ''


setattr(SymbolMatch, '__module__', 'dex_connectors.alphavantage.models')


# SymbolSearchOutput contains the provider's best matching symbols.
@dataclass(frozen=True, slots=True)
class SymbolSearchOutput:
    # Matches are ordered by provider relevance.
    matches: tuple[SymbolMatch, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'matches', _replace_nil_slices(self.matches, 1))


SymbolSearchOutput.__annotations__['matches'] = tuple[SymbolMatch, ...] | None
SymbolSearchOutput.__dataclass_fields__['matches'].type = tuple[SymbolMatch, ...] | None
setattr(SymbolSearchOutput, '__module__', 'dex_connectors.alphavantage.models')


# CurrencyPairInput identifies a fiat or crypto currency pair.
@dataclass(frozen=True, slots=True)
class CurrencyPairInput:
    # FromCurrency is the three-letter source currency code.
    from_currency: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromCurrency'})
    # ToCurrency is the three-letter destination currency code.
    to_currency: str = _dataclass_field(default='', metadata={'dex_json_name': 'toCurrency'})


setattr(CurrencyPairInput, '__module__', 'dex_connectors.alphavantage.models')


# CurrencyExchangeRateOutput contains one provider exchange rate.
@dataclass(frozen=True, slots=True)
class CurrencyExchangeRateOutput:
    # FromCurrency is the source code.
    from_currency: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromCurrency'})
    # ToCurrency is the destination code.
    to_currency: str = _dataclass_field(default='', metadata={'dex_json_name': 'toCurrency'})
    # Rate is the decimal exchange rate string.
    rate: str = ''
    # LastRefreshed is the provider timestamp in its stated time zone.
    last_refreshed: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastRefreshed'})


setattr(CurrencyExchangeRateOutput, '__module__', 'dex_connectors.alphavantage.models')


# MarketStatusInput optionally filters global trading venues by region.
@dataclass(frozen=True, slots=True)
class MarketStatusInput:
    # Region is an exact provider region name; blank returns all venues.
    region: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(MarketStatusInput, '__module__', 'dex_connectors.alphavantage.models')


# TradingMarket identifies a venue's current open or closed state.
@dataclass(frozen=True, slots=True)
class TradingMarket:
    # MarketType is the venue asset class.
    market_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'marketType'})
    # Region is the venue's geographic market.
    region: str = ''
    # PrimaryExchanges lists the venue exchanges.
    primary_exchanges: str = _dataclass_field(default='', metadata={'dex_json_name': 'primaryExchanges'})
    # CurrentStatus is the provider's open or closed status.
    current_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'currentStatus'})


setattr(TradingMarket, '__module__', 'dex_connectors.alphavantage.models')


# MarketStatusOutput contains current global trading venue states.
@dataclass(frozen=True, slots=True)
class MarketStatusOutput:
    # Markets lists the provider venues.
    markets: tuple[TradingMarket, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'markets', _replace_nil_slices(self.markets, 1))


MarketStatusOutput.__annotations__['markets'] = tuple[TradingMarket, ...] | None
MarketStatusOutput.__dataclass_fields__['markets'].type = tuple[TradingMarket, ...] | None
setattr(MarketStatusOutput, '__module__', 'dex_connectors.alphavantage.models')


# MarketMoversInput optionally limits each returned ticker list.
@dataclass(frozen=True, slots=True)
class MarketMoversInput:
    # Limit is the number of tickers per list, 1 to 20; zero returns all provider entries.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(MarketMoversInput, '__module__', 'dex_connectors.alphavantage.models')


# MarketMover contains a US ticker's most recent price.
@dataclass(frozen=True, slots=True)
class MarketMover:
    # Ticker is the stock ticker.
    ticker: str = ''
    # Price is its decimal price string.
    price: str = ''


setattr(MarketMover, '__module__', 'dex_connectors.alphavantage.models')


# MarketMoversOutput contains the provider's top US ticker lists.
@dataclass(frozen=True, slots=True)
class MarketMoversOutput:
    # LastUpdated is the provider's update timestamp.
    last_updated: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastUpdated'})
    # TopGainers lists rising tickers.
    top_gainers: tuple[MarketMover, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'topGainers'})
    # TopLosers lists falling tickers.
    top_losers: tuple[MarketMover, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'topLosers'})
    # MostActivelyTraded lists high-volume tickers.
    most_actively_traded: tuple[MarketMover, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'mostActivelyTraded'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'top_gainers', _replace_nil_slices(self.top_gainers, 1))
        object.__setattr__(self, 'top_losers', _replace_nil_slices(self.top_losers, 1))
        object.__setattr__(self, 'most_actively_traded', _replace_nil_slices(self.most_actively_traded, 1))


MarketMoversOutput.__annotations__['top_gainers'] = tuple[MarketMover, ...] | None
MarketMoversOutput.__dataclass_fields__['top_gainers'].type = tuple[MarketMover, ...] | None
MarketMoversOutput.__annotations__['top_losers'] = tuple[MarketMover, ...] | None
MarketMoversOutput.__dataclass_fields__['top_losers'].type = tuple[MarketMover, ...] | None
MarketMoversOutput.__annotations__['most_actively_traded'] = tuple[MarketMover, ...] | None
MarketMoversOutput.__dataclass_fields__['most_actively_traded'].type = tuple[MarketMover, ...] | None
setattr(MarketMoversOutput, '__module__', 'dex_connectors.alphavantage.models')
