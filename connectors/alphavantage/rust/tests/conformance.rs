// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_alphavantage::{Client, Credentials};
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_market_queries() {
    const ORIGIN: &str = "https://www.alphavantage.co";
    http_query_operations::replay("alphavantage", ORIGIN, |scenario| {
        let mut credentials = HashMap::new();
        if !scenario.name.ends_with("-missing-key") {
            credentials.insert(
                scenario.connection.clone(),
                Credentials {
                    api_key: SecretString::new("test-key-123"),
                },
            );
        }
        let limit = if scenario.name.ends_with("-over-limit") {
            12
        } else {
            1048576
        };
        let client = Arc::new(
            Client::with_http_client(
                Arc::new(StaticCredentialProvider::new(credentials)),
                scenario.http.clone(),
                limit,
                ORIGIN,
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "getGlobalQuote" => scenario.check(client.get_global_quote()),
            "getTimeSeriesDaily" => scenario.check(client.get_time_series_daily()),
            "searchSymbols" => scenario.check(client.search_symbols()),
            "getCurrencyExchangeRate" => scenario.check(client.get_currency_exchange_rate()),
            "getMarketStatus" => scenario.check(client.get_market_status()),
            "getTopGainersLosers" => scenario.check(client.get_top_gainers_losers()),
            other => panic!("unrecognized AlphaVantage operation {other}"),
        }
    });
}
