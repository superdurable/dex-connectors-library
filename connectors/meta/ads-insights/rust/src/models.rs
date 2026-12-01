// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// An ad, ad set, or campaign identity and delivery status.
#[derive(Clone, Debug, Default, Deserialize, Eq, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AdMetadata {
    /// Stable numeric Meta object ID.
    pub id: String,
    /// Name displayed in Ads Manager.
    pub name: String,
    /// Status configured for the object.
    pub status: String,
    /// Delivery status after parent and review effects.
    pub effective_status: String,
}

/// Select one ad by ID.
#[derive(Clone, Debug, Default, Deserialize, Eq, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetAdInput {
    /// Numeric ad ID from Ads Manager.
    pub ad_id: String,
}

/// Select one cursor page in an ad account collection.
#[derive(Clone, Debug, Default, Deserialize, Eq, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListMarketingObjectsInput {
    /// Numeric ad account ID without the act_ prefix.
    pub account_id: String,
    /// Maximum object count from 1 to 500, or zero for the provider default.
    pub limit: i64,
    /// Opaque cursor from the previous page, or blank to begin.
    pub after: String,
}

/// An ordered collection page from Meta.
#[derive(Clone, Debug, Default, Deserialize, Eq, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MarketingObjectsPage {
    /// Object metadata in provider order.
    pub objects: Vec<AdMetadata>,
    /// Cursor for the next page, or blank when pagination ends.
    pub next_cursor: String,
}

/// Select one page of performance metrics.
#[derive(Clone, Debug, Default, Deserialize, Eq, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetInsightsInput {
    /// Numeric object ID or an ad account ID with the act_ prefix.
    pub object_id: String,
    /// Date preset such as last_7d, or blank for the provider window.
    pub date_preset: String,
    /// Maximum row count from 1 to 500, or zero for the provider default.
    pub limit: i64,
    /// Opaque cursor from the previous page, or blank to begin.
    pub after: String,
}

/// An ordered page of performance metrics.
#[derive(Clone, Debug, Default, Deserialize, Eq, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct InsightsPage {
    /// Rows in provider order.
    pub rows: Vec<InsightMetrics>,
    /// Cursor for the next page, or blank when pagination ends.
    pub next_cursor: String,
}

/// Meta performance metrics with decimal values stored as text.
#[derive(Clone, Debug, Default, Deserialize, Eq, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct InsightMetrics {
    /// Numeric Meta ad account ID.
    pub account_id: String,
    /// Campaign ID when reported.
    pub campaign_id: String,
    /// Ad set ID when reported.
    pub ad_set_id: String,
    /// Ad ID when reported.
    pub ad_id: String,
    /// First reporting date in YYYY-MM-DD form.
    pub date_start: String,
    /// Last reporting date in YYYY-MM-DD form.
    pub date_stop: String,
    /// Impression count as decimal text.
    pub impressions: String,
    /// Click count as decimal text.
    pub clicks: String,
    /// Spend as decimal text in the account currency.
    pub spend: String,
}
