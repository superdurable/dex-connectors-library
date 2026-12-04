# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Project Alpha Vantage responses into the Go contract's string-valued models."""

from typing import Any

from .models import (
    CurrencyExchangeRateOutput,
    DailyPrice,
    DailySeriesOutput,
    GlobalQuoteOutput,
    MarketMover,
    MarketMoversOutput,
    MarketStatusOutput,
    SymbolMatch,
    SymbolSearchOutput,
    TradingMarket,
)


class NoDataError(ValueError):
    """The provider returned an empty quote or exchange rate."""


def reject_nonfinite_number(token: str) -> None:
    raise ValueError("invalid JSON number")


class WireObject(dict[str, Any]):
    """Retain member order for Go's case-insensitive struct decoding."""

    def __init__(self, pairs: list[tuple[str, Any]]) -> None:
        super().__init__(pairs)
        self.pairs = pairs


def _members(value: object, name: str) -> list[Any]:
    if value is None:
        return []
    if not isinstance(value, WireObject):
        raise ValueError("expected a provider object")
    return [member for key, member in value.pairs if key.casefold() == name.casefold()]


def _text_fields(value: object, names: tuple[str, ...], prior: tuple[str, ...] = ()) -> tuple[str, ...]:
    fields = list(prior or ("",) * len(names))
    for index, name in enumerate(names):
        for member in _members(value, name):
            if member is None:
                continue
            if not isinstance(member, str):
                raise ValueError("expected a provider string")
            fields[index] = member
    return tuple(fields)


def _rows(document: object, key: str, names: tuple[str, ...]) -> list[tuple[str, ...]]:
    # Go decodes repeated array members into the same backing slice.
    backing: list[tuple[str, ...]] = []
    rows: list[tuple[str, ...]] | None = None
    for member in _members(document, key):
        if member is None:
            rows = None
            backing.clear()
        elif isinstance(member, list):
            if not member:
                backing.clear()
            rows = [
                _text_fields(entry, names, backing[i] if i < len(backing) else ())
                for i, entry in enumerate(member)
            ]
            backing[: len(rows)] = rows
        else:
            raise ValueError("expected a provider array")
    if rows is None or any(not all(row) for row in rows):
        raise ValueError("missing or incomplete provider rows")
    return rows


def decode_matches(document: object) -> SymbolSearchOutput:
    """Preserve provider match order and project only public symbol metadata."""
    rows = _rows(document, "bestMatches", ("1. symbol", "2. name", "4. region"))
    return SymbolSearchOutput(tuple(SymbolMatch(*row) for row in rows))


def decode_currency(document: object) -> CurrencyExchangeRateOutput:
    """Keep the provider's exact decimal string and timestamp."""
    names = ("1. From_Currency Code", "3. To_Currency Code", "5. Exchange Rate", "6. Last Refreshed")
    fields: tuple[str, ...] = ("", "", "", "")
    for rate in _members(document, "Realtime Currency Exchange Rate"):
        fields = _text_fields(rate, names, fields)
    if not any(fields[:3]):
        raise NoDataError()
    if not all(fields):
        raise ValueError("incomplete currency quote")
    return CurrencyExchangeRateOutput(*fields)


def decode_markets(document: object, region: str) -> MarketStatusOutput:
    """Validate all venues before applying the exact region selection."""
    rows = _rows(document, "markets", ("market_type", "region", "primary_exchanges", "current_status"))
    return MarketStatusOutput(tuple(TradingMarket(*row) for row in rows if not region or row[1] == region))


def decode_movers(document: object, limit: int) -> MarketMoversOutput:
    """Validate all three rankings before limiting each list independently."""
    (updated,) = _text_fields(document, ("last_updated",))
    if not updated:
        raise ValueError("missing update timestamp")

    def movers(key: str) -> tuple[MarketMover, ...]:
        rows = _rows(document, key, ("ticker", "price"))
        return tuple(MarketMover(*row) for row in rows[: limit or None])

    return MarketMoversOutput(
        updated, movers("top_gainers"), movers("top_losers"), movers("most_actively_traded")
    )


def decode_global_quote(document: object) -> GlobalQuoteOutput:
    """Return the latest quote after overlaying provider fields in wire order."""
    names = ("01. symbol", "05. price", "07. latest trading day")
    values: tuple[str, ...] = ("", "", "")
    for quote in _members(document, "Global Quote"):
        values = _text_fields(quote, names, values)
    if not any(values):
        raise NoDataError
    if not all(values):
        raise ValueError("incomplete quote")
    return GlobalQuoteOutput(*values)


def decode_daily(document: object, symbol: str) -> DailySeriesOutput:
    """Return compact daily prices in descending date order."""
    dates: dict[str, tuple[str, ...]] = {}
    names = ("1. open", "2. high", "3. low", "4. close", "5. volume")
    for series in _members(document, "Time Series (Daily)"):
        if series is None:
            dates.clear()
            continue
        if not isinstance(series, WireObject):
            raise ValueError("expected provider series")
        for date, day in series.pairs:
            dates[date] = _text_fields(day, names)
    if not dates:
        raise NoDataError
    if any(not all(fields) for fields in dates.values()):
        raise ValueError("incomplete daily prices")
    return DailySeriesOutput(
        symbol, tuple(DailyPrice(date, *dates[date]) for date in sorted(dates, reverse=True))
    )
