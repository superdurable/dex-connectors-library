# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_CURRENCY_EXCHANGE_RATE_DEFINITION, GET_GLOBAL_QUOTE_DEFINITION, GET_MARKET_STATUS_DEFINITION, GET_TIME_SERIES_DAILY_DEFINITION, GET_TOP_GAINERS_LOSERS_DEFINITION, SEARCH_SYMBOLS_DEFINITION
from ..models import CurrencyExchangeRateOutput, CurrencyPairInput, DailySeriesOutput, GlobalQuoteOutput, MarketMoversInput, MarketMoversOutput, MarketStatusInput, MarketStatusOutput, StockInput, SymbolSearchInput, SymbolSearchOutput

class Connection:

    __slots__ = ('_get_global_quote', '_get_time_series_daily', '_search_symbols', '_get_currency_exchange_rate', '_get_market_status', '_get_top_gainers_losers', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_global_quote: Query[StockInput, GlobalQuoteOutput],
        get_time_series_daily: Query[StockInput, DailySeriesOutput],
        search_symbols: Query[SymbolSearchInput, SymbolSearchOutput],
        get_currency_exchange_rate: Query[CurrencyPairInput, CurrencyExchangeRateOutput],
        get_market_status: Query[MarketStatusInput, MarketStatusOutput],
        get_top_gainers_losers: Query[MarketMoversInput, MarketMoversOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_global_quote is None or get_time_series_daily is None or search_symbols is None or get_currency_exchange_rate is None or get_market_status is None or get_top_gainers_losers is None:
            raise ValueError("Alpha Vantage connection provider and operations are required")
        if get_global_quote.definition().operation != GET_GLOBAL_QUOTE_DEFINITION.operation:
            raise ValueError("Alpha Vantage connection operation identity differs")
        if get_time_series_daily.definition().operation != GET_TIME_SERIES_DAILY_DEFINITION.operation:
            raise ValueError("Alpha Vantage connection operation identity differs")
        if search_symbols.definition().operation != SEARCH_SYMBOLS_DEFINITION.operation:
            raise ValueError("Alpha Vantage connection operation identity differs")
        if get_currency_exchange_rate.definition().operation != GET_CURRENCY_EXCHANGE_RATE_DEFINITION.operation:
            raise ValueError("Alpha Vantage connection operation identity differs")
        if get_market_status.definition().operation != GET_MARKET_STATUS_DEFINITION.operation:
            raise ValueError("Alpha Vantage connection operation identity differs")
        if get_top_gainers_losers.definition().operation != GET_TOP_GAINERS_LOSERS_DEFINITION.operation:
            raise ValueError("Alpha Vantage connection operation identity differs")
        self.reference = reference
        self._get_global_quote = get_global_quote
        self._get_time_series_daily = get_time_series_daily
        self._search_symbols = search_symbols
        self._get_currency_exchange_rate = get_currency_exchange_rate
        self._get_market_status = get_market_status
        self._get_top_gainers_losers = get_top_gainers_losers
        self._client = client

    def get_global_quote(self) -> Query[StockInput, GlobalQuoteOutput]:
        return self._get_global_quote

    def get_time_series_daily(self) -> Query[StockInput, DailySeriesOutput]:
        return self._get_time_series_daily

    def search_symbols(self) -> Query[SymbolSearchInput, SymbolSearchOutput]:
        return self._search_symbols

    def get_currency_exchange_rate(self) -> Query[CurrencyPairInput, CurrencyExchangeRateOutput]:
        return self._get_currency_exchange_rate

    def get_market_status(self) -> Query[MarketStatusInput, MarketStatusOutput]:
        return self._get_market_status

    def get_top_gainers_losers(self) -> Query[MarketMoversInput, MarketMoversOutput]:
        return self._get_top_gainers_losers

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "alphavantage.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Alpha Vantage connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.alphavantage.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Alpha Vantage client is required")
    return Connection(reference, client.get_global_quote(), client.get_time_series_daily(), client.search_symbols(), client.get_currency_exchange_rate(), client.get_market_status(), client.get_top_gainers_losers(), client)

setattr(new_connection, '__module__', 'dex_connectors.alphavantage.connection')


def new_connection_with_operations(
    get_global_quote: Query[StockInput, GlobalQuoteOutput],
    get_time_series_daily: Query[StockInput, DailySeriesOutput],
    search_symbols: Query[SymbolSearchInput, SymbolSearchOutput],
    get_currency_exchange_rate: Query[CurrencyPairInput, CurrencyExchangeRateOutput],
    get_market_status: Query[MarketStatusInput, MarketStatusOutput],
    get_top_gainers_losers: Query[MarketMoversInput, MarketMoversOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_global_quote, get_time_series_daily, search_symbols, get_currency_exchange_rate, get_market_status, get_top_gainers_losers)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.alphavantage.connection')


class CredentialMaterialError(ValueError):
    "Stored Alpha Vantage credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Alpha Vantage stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Alpha Vantage stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Alpha Vantage credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Alpha Vantage credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Alpha Vantage connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Alpha Vantage project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Alpha Vantage project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.alphavantage.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Alpha Vantage configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Alpha Vantage configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Alpha Vantage configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Alpha Vantage configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
