# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Public model names backed by Go-derived generated dataclasses."""

from ._generated.models import CurrencyExchangeRateOutput as CurrencyExchangeRateOutput
from ._generated.models import CurrencyPairInput as CurrencyPairInput
from ._generated.models import (
    DailyPrice as DailyPrice,
)
from ._generated.models import DailySeriesOutput as DailySeriesOutput
from ._generated.models import (
    GlobalQuoteOutput as GlobalQuoteOutput,
)
from ._generated.models import MarketMover as MarketMover
from ._generated.models import MarketMoversInput as MarketMoversInput
from ._generated.models import MarketMoversOutput as MarketMoversOutput
from ._generated.models import MarketStatusInput as MarketStatusInput
from ._generated.models import MarketStatusOutput as MarketStatusOutput
from ._generated.models import (
    StockInput as StockInput,
)
from ._generated.models import SymbolMatch as SymbolMatch
from ._generated.models import SymbolSearchInput as SymbolSearchInput
from ._generated.models import SymbolSearchOutput as SymbolSearchOutput
from ._generated.models import TradingMarket as TradingMarket

DailySeriesOutput.__doc__ = "Symbol and its compact daily series, newest day first."

StockInput.__doc__ = "Ticker symbol such as IBM: 1 to 25 letters, digits, '.', '_', or '-'."
GlobalQuoteOutput.__doc__ = "Latest quote; price is Alpha Vantage's decimal text and the day is YYYY-MM-DD."
DailyPrice.__doc__ = "One trading day's prices and volume as Alpha Vantage's decimal text."
