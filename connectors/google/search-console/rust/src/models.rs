// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// ListSitesInput requests properties visible to the connected Google user.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ListSitesInput {}

/// Site describes one Search Console property and the user's permission.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct Site {
    /// SiteURL is a URL-prefix property or a sc-domain property identifier.
    #[serde(rename = "siteUrl")]
    pub site_url: String,
    /// PermissionLevel is the Google-issued permission for this user.
    #[serde(rename = "permissionLevel")]
    pub permission_level: String,
}

/// SitesPage contains the bounded set returned by Search Console.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct SitesPage {
    /// Sites are the accessible Search Console properties.
    #[serde(rename = "sites")]
    pub sites: Vec<Site>,
}

/// GetSiteInput selects one accessible Search Console property.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct GetSiteInput {
    /// SiteURL is the exact URL-prefix or sc-domain property identifier.
    #[serde(rename = "siteUrl")]
    pub site_url: String,
}

/// QuerySearchAnalyticsInput selects search traffic rows for one date range.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct QuerySearchAnalyticsInput {
    /// SiteURL is the exact property identifier from Search Console.
    #[serde(rename = "siteUrl")]
    pub site_url: String,
    /// StartDate is the inclusive YYYY-MM-DD Pacific date.
    #[serde(rename = "startDate")]
    pub start_date: String,
    /// EndDate is the inclusive YYYY-MM-DD Pacific date.
    #[serde(rename = "endDate")]
    pub end_date: String,
    /// Dimensions group rows, for example date, query, page, country, or device.
    #[serde(rename = "dimensions", skip_serializing_if = "Vec::is_empty")]
    pub dimensions: Vec<String>,
    /// SearchType selects web, image, video, news, discover, or googleNews; blank uses web.
    #[serde(rename = "type", skip_serializing_if = "String::is_empty")]
    pub search_type: String,
    /// RowLimit is 1 through 25000; zero uses Google's default.
    #[serde(rename = "rowLimit", skip_serializing_if = "is_zero")]
    pub row_limit: i64,
    /// StartRow is the non-negative zero-based pagination offset.
    #[serde(rename = "startRow", skip_serializing_if = "is_zero")]
    pub start_row: i64,
}

/// SearchAnalyticsRow is one group of search performance metrics.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct SearchAnalyticsRow {
    /// Keys contain dimension values in request order.
    #[serde(rename = "keys", skip_serializing_if = "Vec::is_empty")]
    pub keys: Vec<String>,
    /// Clicks counts search result clicks.
    #[serde(rename = "clicks")]
    pub clicks: f64,
    /// Impressions counts search result impressions.
    #[serde(rename = "impressions")]
    pub impressions: f64,
    /// CTR is clicks divided by impressions.
    #[serde(rename = "ctr")]
    pub ctr: f64,
    /// Position is the average search result position.
    #[serde(rename = "position")]
    pub position: f64,
}

/// SearchAnalyticsResult contains one bounded set of performance rows.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct SearchAnalyticsResult {
    /// Rows are grouped search performance metrics.
    #[serde(rename = "rows")]
    pub rows: Vec<SearchAnalyticsRow>,
    /// ResponseAggregationType identifies Google's aggregation mode.
    #[serde(
        rename = "responseAggregationType",
        skip_serializing_if = "String::is_empty"
    )]
    pub response_aggregation_type: String,
}

/// Sitemap is a submitted sitemap's status metadata.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct Sitemap {
    /// Path is the submitted sitemap URL.
    #[serde(rename = "path")]
    pub path: String,
    /// Type is Google's sitemap type.
    #[serde(rename = "type", skip_serializing_if = "String::is_empty")]
    pub sitemap_type: String,
    /// LastSubmitted is the provider's submission timestamp.
    #[serde(rename = "lastSubmitted", skip_serializing_if = "String::is_empty")]
    pub last_submitted: String,
    /// LastDownloaded is the provider's last download timestamp.
    #[serde(rename = "lastDownloaded", skip_serializing_if = "String::is_empty")]
    pub last_downloaded: String,
    /// IsPending indicates Google has not yet processed it.
    #[serde(rename = "isPending", skip_serializing_if = "is_false")]
    pub is_pending: bool,
    /// IsSitemapsIndex indicates the sitemap is an index.
    #[serde(rename = "isSitemapsIndex", skip_serializing_if = "is_false")]
    pub is_sitemaps_index: bool,
    /// Errors is the number of processing errors.
    #[serde(
        rename = "errors",
        skip_serializing_if = "Option::is_none",
        deserialize_with = "read_count"
    )]
    pub errors: Option<i64>,
    /// Warnings is the number of processing warnings.
    #[serde(
        rename = "warnings",
        skip_serializing_if = "Option::is_none",
        deserialize_with = "read_count"
    )]
    pub warnings: Option<i64>,
}

/// SitemapsPage contains the returned sitemaps for one property.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct SitemapsPage {
    /// Sitemaps are the submitted sitemaps.
    #[serde(rename = "sitemaps")]
    pub sitemaps: Vec<Sitemap>,
}

/// ListSitemapsInput selects a property's sitemaps.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ListSitemapsInput {
    /// SiteURL is the exact Search Console property identifier.
    #[serde(rename = "siteUrl")]
    pub site_url: String,
    /// SitemapIndex optionally filters to children of this sitemap index URL.
    #[serde(rename = "sitemapIndex", skip_serializing_if = "String::is_empty")]
    pub sitemap_index: String,
}

/// GetSitemapInput selects one submitted sitemap.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct GetSitemapInput {
    /// SiteURL is the exact Search Console property identifier.
    #[serde(rename = "siteUrl")]
    pub site_url: String,
    /// FeedPath is the full submitted sitemap URL.
    #[serde(rename = "feedPath")]
    pub feed_path: String,
}

/// InspectURLInput selects a page in one Search Console property.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct InspectURLInput {
    /// SiteURL is the exact Search Console property identifier.
    #[serde(rename = "siteUrl")]
    pub site_url: String,
    /// InspectionURL is the full page URL under that property.
    #[serde(rename = "inspectionUrl")]
    pub inspection_url: String,
    /// LanguageCode is an optional BCP-47 translation language; blank uses English.
    #[serde(rename = "languageCode", skip_serializing_if = "String::is_empty")]
    pub language_code: String,
}

/// IndexStatusResult is Google's indexed status for one page URL.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct IndexStatusResult {
    /// Verdict summarizes whether the URL is indexed.
    #[serde(rename = "verdict", skip_serializing_if = "String::is_empty")]
    pub verdict: String,
    /// CoverageState describes Google's coverage result.
    #[serde(rename = "coverageState", skip_serializing_if = "String::is_empty")]
    pub coverage_state: String,
    /// IndexingState describes indexing allowance.
    #[serde(rename = "indexingState", skip_serializing_if = "String::is_empty")]
    pub indexing_state: String,
    /// PageFetchState describes Google's fetch result.
    #[serde(rename = "pageFetchState", skip_serializing_if = "String::is_empty")]
    pub page_fetch_state: String,
    /// LastCrawlTime is the provider's last crawl timestamp.
    #[serde(rename = "lastCrawlTime", skip_serializing_if = "String::is_empty")]
    pub last_crawl_time: String,
    /// GoogleCanonical is Google's selected canonical URL.
    #[serde(rename = "googleCanonical", skip_serializing_if = "String::is_empty")]
    pub google_canonical: String,
    /// UserCanonical is the site's declared canonical URL.
    #[serde(rename = "userCanonical", skip_serializing_if = "String::is_empty")]
    pub user_canonical: String,
}

/// URLInspectionResult contains Google's index status for a page.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct URLInspectionResult {
    /// IndexStatusResult is the indexed status, when available.
    #[serde(rename = "indexStatusResult")]
    pub index_status_result: IndexStatusResult,
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}
fn is_false(value: &bool) -> bool {
    !*value
}
fn read_count<'de, D: serde::Deserializer<'de>>(de: D) -> Result<Option<i64>, D::Error> {
    let value = Option::<serde_json::Value>::deserialize(de)?;
    let Some(value) = value else { return Ok(None) };
    let count = match value {
        serde_json::Value::String(s) => serde_json::from_str::<i64>(&s)
            .ok()
            .filter(|_| s.trim() == s),
        value => value.as_i64(),
    };
    count
        .filter(|count| *count >= 0)
        .map(Some)
        .ok_or_else(|| serde::de::Error::custom("invalid sitemap count"))
}
