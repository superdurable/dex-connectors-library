// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions as definitions,
    market_data::{self, MarketDataError, Members},
    models::*,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp::*,
};
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

impl Client {
    fn read_market<T: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        params: &[(&str, &str)],
        has_not_found: bool,
        decode: impl FnOnce(&Members) -> Result<T, MarketDataError>,
    ) -> QueryAttempt<T> {
        let credentials = match self.credentials.resolve(call) {
            Ok(value) if is_header_safe_credential(value.api_key.reveal()) => value,
            _ => {
                return failed(
                    operation,
                    "defect",
                    FailureKind::Authentication,
                    "connection credentials are unavailable or invalid",
                );
            }
        };
        let mut query: BTreeMap<_, _> = params
            .iter()
            .map(|(k, v)| (k.to_string(), vec![v.to_string()]))
            .collect();
        query.insert(
            "apikey".into(),
            vec![credentials.api_key.reveal().to_owned()],
        );
        let request = ProviderHttpRequest::new(
            "GET",
            format!("{}/query?{}", self.base_url, encode_query_values(&query)),
        )
        .header("Accept", "application/json");
        let retry = |kind, message, delay| {
            QueryAttempt::retry(
                Failure::new(kind, "alphavantage", operation, message),
                delay,
            )
        };
        let mut response = match self.http.send_traced(&request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "provider request failed", 0.0),
        };
        let delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            200 => {}
            429 => {
                return retry(
                    FailureKind::RateLimit,
                    "provider rate limited the request",
                    delay,
                );
            }
            408 | 500.. => {
                return retry(
                    FailureKind::Availability,
                    "provider is temporarily unavailable",
                    delay,
                );
            }
            404 if has_not_found => {
                return failed(
                    operation,
                    "notFound",
                    FailureKind::NotFound,
                    "provider did not find the resource",
                );
            }
            _ => {
                return failed(
                    operation,
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "provider rejected the request",
                );
            }
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(bytes) => bytes,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    operation,
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "provider response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(
                    FailureKind::Availability,
                    "provider response was interrupted",
                    0.0,
                );
            }
        };
        let document = Members::parse(&String::from_utf8_lossy(&body));
        if let Ok(fields) = &document {
            let info = fields.exact("Information");
            let message = info
                .and_then(|v| serde_json::from_str::<String>(v.get()).ok())
                .unwrap_or_default()
                .to_lowercase();
            if fields.exact("Note").is_some()
                || ["rate limit", "call frequency", "requests per day"]
                    .iter()
                    .any(|pattern| message.contains(pattern))
            {
                return retry(
                    FailureKind::RateLimit,
                    "Alpha Vantage rate limit notice",
                    0.0,
                );
            }
            if info.is_some() || fields.exact("Error Message").is_some() {
                return failed(
                    operation,
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "Alpha Vantage rejected the request",
                );
            }
        }
        match document.and_then(|v| decode(&v)) {
            Ok(value) => QueryAttempt::branch("found", value, Receipt::default(), None),
            Err(MarketDataError::NoData) if has_not_found => failed(
                operation,
                "notFound",
                FailureKind::NotFound,
                "Alpha Vantage returned no data",
            ),
            Err(_) => failed(
                operation,
                "invalidResponse",
                FailureKind::Protocol,
                "provider returned an invalid response",
            ),
        }
    }
}
fn failed<T: Default>(
    operation: &str,
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<T> {
    QueryAttempt::branch(
        branch,
        T::default(),
        Receipt::default(),
        Some(Failure::new(kind, "alphavantage", operation, message)),
    )
}
fn valid_symbol(s: &str) -> bool {
    !s.is_empty()
        && s.len() <= 25
        && s.as_bytes()[0].is_ascii_alphanumeric()
        && s.bytes()
            .all(|b| b.is_ascii_alphanumeric() || b"._-".contains(&b))
}
fn valid_currency(s: &str) -> bool {
    s.len() == 3 && s.bytes().all(|b| b.is_ascii_uppercase())
}

/// Read the latest quote for a ticker.
pub struct GetGlobalQuoteOperation(pub(crate) Arc<Client>);
impl Query for GetGlobalQuoteOperation {
    type Input = StockInput;
    type Output = GlobalQuoteOutput;
    fn definition(&self) -> QueryDefinition {
        definitions::GetGlobalQuote::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !(valid_symbol(&input.symbol)) {
            return failed(
                "getGlobalQuote",
                "defect",
                FailureKind::Validation,
                "symbol is invalid",
            );
        }
        self.0.read_market(
            call,
            "getGlobalQuote",
            &[("function", "GLOBAL_QUOTE"), ("symbol", &input.symbol)],
            true,
            market_data::quote,
        )
    }
}
/// Bind the getGlobalQuote Query to the named connection and application branch targets.
pub fn new_get_global_quote_step<I>(
    config: QueryStepConfig<I, GetGlobalQuoteOperation>,
) -> Result<QueryStep<I, GetGlobalQuoteOperation>, ValidationError> {
    if config.connection.provider != "alphavantage" {
        return Err(ValidationError::new(
            "Alpha Vantage connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Read compact daily prices for a ticker.
pub struct GetTimeSeriesDailyOperation(pub(crate) Arc<Client>);
impl Query for GetTimeSeriesDailyOperation {
    type Input = StockInput;
    type Output = DailySeriesOutput;
    fn definition(&self) -> QueryDefinition {
        definitions::GetTimeSeriesDaily::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !(valid_symbol(&input.symbol)) {
            return failed(
                "getTimeSeriesDaily",
                "defect",
                FailureKind::Validation,
                "symbol is invalid",
            );
        }
        self.0.read_market(
            call,
            "getTimeSeriesDaily",
            &[
                ("function", "TIME_SERIES_DAILY"),
                ("symbol", &input.symbol),
                ("outputsize", "compact"),
            ],
            true,
            |d| market_data::daily(d, &input.symbol),
        )
    }
}
/// Bind the getTimeSeriesDaily Query to the named connection and application branch targets.
pub fn new_get_time_series_daily_step<I>(
    config: QueryStepConfig<I, GetTimeSeriesDailyOperation>,
) -> Result<QueryStep<I, GetTimeSeriesDailyOperation>, ValidationError> {
    if config.connection.provider != "alphavantage" {
        return Err(ValidationError::new(
            "Alpha Vantage connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Search ticker symbols by keyword.
pub struct SearchSymbolsOperation(pub(crate) Arc<Client>);
impl Query for SearchSymbolsOperation {
    type Input = SymbolSearchInput;
    type Output = SymbolSearchOutput;
    fn definition(&self) -> QueryDefinition {
        definitions::SearchSymbols::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !(!input.keywords.trim().is_empty() && input.keywords.len() <= 100) {
            return failed(
                "searchSymbols",
                "defect",
                FailureKind::Validation,
                "keywords must contain 1 to 100 bytes",
            );
        }
        self.0.read_market(
            call,
            "searchSymbols",
            &[("function", "SYMBOL_SEARCH"), ("keywords", &input.keywords)],
            false,
            market_data::search,
        )
    }
}
/// Bind the searchSymbols Query to the named connection and application branch targets.
pub fn new_search_symbols_step<I>(
    config: QueryStepConfig<I, SearchSymbolsOperation>,
) -> Result<QueryStep<I, SearchSymbolsOperation>, ValidationError> {
    if config.connection.provider != "alphavantage" {
        return Err(ValidationError::new(
            "Alpha Vantage connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Read the exchange rate for a currency pair.
pub struct GetCurrencyExchangeRateOperation(pub(crate) Arc<Client>);
impl Query for GetCurrencyExchangeRateOperation {
    type Input = CurrencyPairInput;
    type Output = CurrencyExchangeRateOutput;
    fn definition(&self) -> QueryDefinition {
        definitions::GetCurrencyExchangeRate::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !(valid_currency(&input.from_currency) && valid_currency(&input.to_currency)) {
            return failed(
                "getCurrencyExchangeRate",
                "defect",
                FailureKind::Validation,
                "currency codes must be three uppercase letters",
            );
        }
        self.0.read_market(
            call,
            "getCurrencyExchangeRate",
            &[
                ("function", "CURRENCY_EXCHANGE_RATE"),
                ("from_currency", &input.from_currency),
                ("to_currency", &input.to_currency),
            ],
            true,
            market_data::currency,
        )
    }
}
/// Bind the getCurrencyExchangeRate Query to the named connection and application branch targets.
pub fn new_get_currency_exchange_rate_step<I>(
    config: QueryStepConfig<I, GetCurrencyExchangeRateOperation>,
) -> Result<QueryStep<I, GetCurrencyExchangeRateOperation>, ValidationError> {
    if config.connection.provider != "alphavantage" {
        return Err(ValidationError::new(
            "Alpha Vantage connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Read trading venue status by region.
pub struct GetMarketStatusOperation(pub(crate) Arc<Client>);
impl Query for GetMarketStatusOperation {
    type Input = MarketStatusInput;
    type Output = MarketStatusOutput;
    fn definition(&self) -> QueryDefinition {
        definitions::GetMarketStatus::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !(input.region.len() <= 100 && !input.region.contains(['\r', '\n'])) {
            return failed(
                "getMarketStatus",
                "defect",
                FailureKind::Validation,
                "region is invalid",
            );
        }
        self.0.read_market(
            call,
            "getMarketStatus",
            &[("function", "MARKET_STATUS")],
            false,
            |d| market_data::status(d, &input.region),
        )
    }
}
/// Bind the getMarketStatus Query to the named connection and application branch targets.
pub fn new_get_market_status_step<I>(
    config: QueryStepConfig<I, GetMarketStatusOperation>,
) -> Result<QueryStep<I, GetMarketStatusOperation>, ValidationError> {
    if config.connection.provider != "alphavantage" {
        return Err(ValidationError::new(
            "Alpha Vantage connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Read the leading US market movers.
pub struct GetTopGainersLosersOperation(pub(crate) Arc<Client>);
impl Query for GetTopGainersLosersOperation {
    type Input = MarketMoversInput;
    type Output = MarketMoversOutput;
    fn definition(&self) -> QueryDefinition {
        definitions::GetTopGainersLosers::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !((0..=20).contains(&input.limit)) {
            return failed(
                "getTopGainersLosers",
                "defect",
                FailureKind::Validation,
                "limit must be 1 to 20 or zero",
            );
        }
        self.0.read_market(
            call,
            "getTopGainersLosers",
            &[("function", "TOP_GAINERS_LOSERS")],
            false,
            |d| market_data::movers(d, input.limit),
        )
    }
}
/// Bind the getTopGainersLosers Query to the named connection and application branch targets.
pub fn new_get_top_gainers_losers_step<I>(
    config: QueryStepConfig<I, GetTopGainersLosersOperation>,
) -> Result<QueryStep<I, GetTopGainersLosersOperation>, ValidationError> {
    if config.connection.provider != "alphavantage" {
        return Err(ValidationError::new(
            "Alpha Vantage connection provider differs",
        ));
    }
    QueryStep::new(config)
}
