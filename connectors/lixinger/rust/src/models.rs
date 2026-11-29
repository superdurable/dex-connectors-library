// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// One to one hundred distinct six-digit stock codes.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListStockCompaniesInput {
    /// Codes without exchange prefixes, in request order.
    #[serde(default)]
    pub stock_codes: Vec<String>,
}

/// One published company listing.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct StockCompany {
    /// Six-digit A-share stock code.
    pub stock_code: String,
    /// Company listing name.
    pub name: String,
    /// Exchange code: sh, sz or bj.
    pub exchange: String,
    /// Provider listing status, blank when absent.
    pub listing_status: String,
}

/// Matching companies in provider order.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ListStockCompaniesOutput {
    /// Matching listings. An empty page contains no matches.
    pub companies: Vec<StockCompany>,
}
