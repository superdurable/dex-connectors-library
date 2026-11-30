// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// StockInput selects one equity symbol such as IBM.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct StockInput {
    /// Symbol is the provider equity ticker; dots and hyphens support global symbols.
    pub symbol: String,
}

/// GlobalQuoteOutput contains the latest provider quote for one equity.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GlobalQuoteOutput {
    /// Symbol is the provider's ticker.
    pub symbol: String,
    /// Price is the decimal price string from Alpha Vantage.
    pub price: String,
    /// LatestTradingDay is the quote's YYYY-MM-DD trading date.
    pub latest_trading_day: String,
}

/// DailyPrice is one raw daily OHLCV record.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DailyPrice {
    /// Date is the YYYY-MM-DD trading date.
    pub date: String,
    /// Open is the raw opening price decimal string.
    pub open: String,
    /// High is the raw daily high decimal string.
    pub high: String,
    /// Low is the raw daily low decimal string.
    pub low: String,
    /// Close is the raw closing price decimal string.
    pub close: String,
    /// Volume is the traded share count string.
    pub volume: String,
}

/// DailySeriesOutput contains up to the provider's compact 100 daily points.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DailySeriesOutput {
    /// Symbol is the requested equity ticker.
    pub symbol: String,
    /// Days are newest first.
    pub days: Vec<DailyPrice>,
}

/// SymbolSearchInput supplies company or ticker keywords to search.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SymbolSearchInput {
    /// Keywords is a nonblank company name or partial ticker.
    pub keywords: String,
}

/// SymbolMatch identifies a symbol returned by Alpha Vantage.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SymbolMatch {
    /// Symbol is the provider ticker.
    pub symbol: String,
    /// Name is the company or fund name.
    pub name: String,
    /// Region names the market region.
    pub region: String,
}

/// SymbolSearchOutput contains the provider's best matching symbols.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SymbolSearchOutput {
    /// Matches are ordered by provider relevance.
    pub matches: Vec<SymbolMatch>,
}

/// CurrencyPairInput identifies a fiat or crypto currency pair.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CurrencyPairInput {
    /// FromCurrency is the three-letter source currency code.
    pub from_currency: String,
    /// ToCurrency is the three-letter destination currency code.
    pub to_currency: String,
}

/// CurrencyExchangeRateOutput contains one provider exchange rate.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CurrencyExchangeRateOutput {
    /// FromCurrency is the source code.
    pub from_currency: String,
    /// ToCurrency is the destination code.
    pub to_currency: String,
    /// Rate is the decimal exchange rate string.
    pub rate: String,
    /// LastRefreshed is the provider timestamp in its stated time zone.
    pub last_refreshed: String,
}

/// MarketStatusInput optionally filters global trading venues by region.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MarketStatusInput {
    /// Region is an exact provider region name; blank returns all venues.
    pub region: String,
}

/// MarketMoversInput optionally limits each returned ticker list.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MarketMoversInput {
    /// Limit is the number of tickers per list, 1 to 20; zero returns all provider entries.
    pub limit: i64,
}

/// TradingMarket identifies a venue's current open or closed state.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct TradingMarket {
    /// MarketType is the venue asset class.
    pub market_type: String,
    /// Region is the venue's geographic market.
    pub region: String,
    /// PrimaryExchanges lists the venue exchanges.
    pub primary_exchanges: String,
    /// CurrentStatus is the provider's open or closed status.
    pub current_status: String,
}

/// MarketStatusOutput contains current global trading venue states.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MarketStatusOutput {
    /// Markets lists the provider venues.
    pub markets: Vec<TradingMarket>,
}

/// MarketMover contains a US ticker's most recent price.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MarketMover {
    /// Ticker is the stock ticker.
    pub ticker: String,
    /// Price is its decimal price string.
    pub price: String,
}

/// MarketMoversOutput contains the provider's top US ticker lists.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MarketMoversOutput {
    /// LastUpdated is the provider's update timestamp.
    pub last_updated: String,
    /// TopGainers lists rising tickers.
    pub top_gainers: Vec<MarketMover>,
    /// TopLosers lists falling tickers.
    pub top_losers: Vec<MarketMover>,
    /// MostActivelyTraded lists high-volume tickers.
    pub most_actively_traded: Vec<MarketMover>,
}
