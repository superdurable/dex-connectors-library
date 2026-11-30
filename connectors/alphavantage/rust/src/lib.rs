// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read stock and currency market data in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod market_data;
mod models;
mod operations;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// API key resolved again on every provider attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Alpha Vantage requires this secret in the apikey query parameter.
    pub api_key: SecretString,
}

/// A validated AlphaVantage API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    max_response_bytes: usize,
    base_url: String,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call credentials.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("alphavantage", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("AlphaVantage connection is missing")?;
        if entry.provider != "alphavantage" {
            return Err("AlphaVantage project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(15);
        let mut limit = 1048576;
        let mut base_url = String::from("https://www.alphavantage.co");
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    base_url = value
                        .as_str()
                        .ok_or("invalid AlphaVantage base URL")?
                        .to_owned();
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid AlphaVantage timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid AlphaVantage response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown AlphaVantage setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("invalid credential fields".into());
                }
                let key = fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .ok_or("missing Alpha Vantage key")?;
                Ok(Credentials {
                    api_key: SecretString::new(key),
                })
            }),
            None,
        )?;
        let address_policy = if base_url.to_ascii_lowercase().starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(timeout, address_policy)?;
        Ok(Self::with_http_client(
            Arc::new(provider),
            http,
            limit,
            &base_url,
        )?)
    }
    /// Bind a private credential source and a bounded HTTP transport. The response limit is in bytes.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new("invalid response size limit"));
        }
        let origin = sdk::providerhttp::validate_base_url(base_url)?
            .trim_end_matches('/')
            .to_owned();
        Ok(Self {
            credentials,
            http,
            base_url: origin,
            max_response_bytes,
        })
    }
    /// Read the latest quote for a ticker.
    pub fn get_global_quote(self: &Arc<Self>) -> GetGlobalQuoteOperation {
        GetGlobalQuoteOperation(self.clone())
    }
    /// Read compact daily prices for a ticker.
    pub fn get_time_series_daily(self: &Arc<Self>) -> GetTimeSeriesDailyOperation {
        GetTimeSeriesDailyOperation(self.clone())
    }
    /// Search ticker symbols by keyword.
    pub fn search_symbols(self: &Arc<Self>) -> SearchSymbolsOperation {
        SearchSymbolsOperation(self.clone())
    }
    /// Read the exchange rate for a currency pair.
    pub fn get_currency_exchange_rate(self: &Arc<Self>) -> GetCurrencyExchangeRateOperation {
        GetCurrencyExchangeRateOperation(self.clone())
    }
    /// Read trading venue status by region.
    pub fn get_market_status(self: &Arc<Self>) -> GetMarketStatusOperation {
        GetMarketStatusOperation(self.clone())
    }
    /// Read the leading US market movers.
    pub fn get_top_gainers_losers(self: &Arc<Self>) -> GetTopGainersLosersOperation {
        GetTopGainersLosersOperation(self.clone())
    }
}
