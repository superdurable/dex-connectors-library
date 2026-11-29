// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// Patent to look up by publication number.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct GetPatentValuationInput {
    /// Publication number identifying the patent.
    #[serde(rename = "publicationNumber")]
    pub publication_number: String,
}
/// Valuation metrics for one patent.
#[derive(Clone, Default, serde::Deserialize, serde::Serialize)]
#[serde(default)]
pub struct GetPatentValuationOutput {
    /// Publication number identifying the patent.
    #[serde(rename = "publicationNumber")]
    pub publication_number: String,
    /// Stable provider identifier for the patent.
    #[serde(rename = "patentID")]
    pub patent_id: String,
    /// Estimated value in US dollars.
    #[serde(rename = "patentValueUSD")]
    pub patent_value_usd: i64,
    /// Legal value score.
    #[serde(rename = "legalScore")]
    pub legal_score: i64,
    /// Market value score.
    #[serde(rename = "marketScore")]
    pub market_score: i64,
    /// Economic value score.
    #[serde(rename = "economyScore")]
    pub economy_score: i64,
    /// Strategic value score.
    #[serde(rename = "strategicScore")]
    pub strategic_score: i64,
    /// Technology value score.
    #[serde(rename = "technologyScore")]
    pub technology_score: i64,
}
