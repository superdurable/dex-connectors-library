// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

fn is_zero(value: &i64) -> bool {
    *value == 0
}

/// RunReportInput selects one GA4 report page with up to nine dimensions and ten metrics.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct RunReportInput {
    /// PropertyID is the numeric GA4 Property ID from Analytics Admin.
    pub property_id: String,
    /// StartDate is the inclusive date in YYYY-MM-DD form.
    pub start_date: String,
    /// EndDate is the inclusive date in YYYY-MM-DD form.
    pub end_date: String,
    /// Dimensions are up to nine GA4 Data API dimension names in requested order.
    #[serde(deserialize_with = "read_array")]
    pub dimensions: Vec<String>,
    /// Metrics are one to ten GA4 Data API metric names in requested order.
    #[serde(deserialize_with = "read_array")]
    pub metrics: Vec<String>,
    /// Limit is the page size from 1 to 10000; zero uses 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
    /// Offset is the zero-based row offset.
    pub offset: i64,
}

/// ReportRow contains ordered dimension and metric strings from one GA4 row.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReportRow {
    /// Dimensions match the input dimension order.
    #[serde(deserialize_with = "read_array")]
    pub dimensions: Vec<String>,
    /// Metrics match the input metric order.
    #[serde(deserialize_with = "read_array")]
    pub metrics: Vec<String>,
}

/// ReportPage is a bounded GA4 report page and the total matching row count.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReportPage {
    /// Rows are at most the requested limit.
    #[serde(deserialize_with = "read_array")]
    pub rows: Vec<ReportRow>,
    /// RowCount is the total number of matching rows across all pages.
    pub row_count: i64,
}

/// GetPropertyInput selects one numeric GA4 property ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetPropertyInput {
    /// PropertyID is the numeric GA4 Property ID from Analytics Admin.
    pub property_id: String,
}

/// Property contains non-secret GA4 property metadata.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Property {
    /// Name is the GA4 resource name, such as properties/123456789.
    pub name: String,
    /// DisplayName is the human-readable name in Analytics Admin.
    pub display_name: String,
    /// TimeZone is the IANA reporting time zone.
    pub time_zone: String,
    /// CurrencyCode is the property's ISO 4217 reporting currency when configured.
    pub currency_code: String,
}

/// ListAudiencesInput selects one page of audiences for a numeric property ID.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListAudiencesInput {
    /// PropertyID is the numeric GA4 Property ID from Analytics Admin.
    pub property_id: String,
    /// PageSize is from 1 to 200; zero uses 50.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// PageToken is Google's opaque cursor from a prior page.
    pub page_token: String,
}

/// Audience contains non-secret identity and display metadata.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Audience {
    /// Name is the GA4 audience resource name.
    pub name: String,
    /// DisplayName is the name visible in Analytics Admin.
    pub display_name: String,
    /// Description is the audience description, which may be blank.
    pub description: String,
}

/// AudiencesPage contains one bounded audience page and optional next token.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct AudiencesPage {
    /// Audiences are the audience identities on this page.
    #[serde(deserialize_with = "read_array")]
    pub audiences: Vec<Audience>,
    /// NextPageToken is Google's opaque cursor; blank means the page is final.
    pub next_page_token: String,
}

/// RunRealtimeReportInput requests a bounded report over the last 30 minutes.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct RunRealtimeReportInput {
    /// PropertyID is the numeric GA4 property ID.
    pub property_id: String,
    /// Dimensions are up to nine realtime dimension names.
    #[serde(deserialize_with = "read_array")]
    pub dimensions: Vec<String>,
    /// Metrics are one to ten realtime metric names.
    #[serde(deserialize_with = "read_array")]
    pub metrics: Vec<String>,
    /// StartMinutesAgo is the older inclusive minute, at most 29; zero with EndMinutesAgo zero uses 29.
    #[serde(skip_serializing_if = "is_zero")]
    pub start_minutes_ago: i64,
    /// EndMinutesAgo is the newer inclusive minute, at most StartMinutesAgo.
    #[serde(skip_serializing_if = "is_zero")]
    pub end_minutes_ago: i64,
    /// Limit is the maximum rows, 1 to 10000; zero uses 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub limit: i64,
}

/// ListPropertiesInput selects one Analytics account and page.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListPropertiesInput {
    /// AccountID is the numeric Analytics account ID from Admin.
    pub account_id: String,
    /// PageSize is 1 to 200; zero uses 50.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// PageToken is the prior page's opaque cursor; blank starts at the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub page_token: String,
}

/// PropertiesPage contains one page of accessible properties.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PropertiesPage {
    /// Properties are property identities and display metadata.
    #[serde(deserialize_with = "read_array")]
    pub properties: Vec<Property>,
    /// NextPageToken is Google's opaque cursor; blank ends pagination.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_page_token: String,
}

/// ListDataStreamsInput selects one property and stream page.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListDataStreamsInput {
    /// PropertyID is the numeric GA4 property ID.
    pub property_id: String,
    /// PageSize is 1 to 200; zero uses 50.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// PageToken is the prior page's opaque cursor; blank starts at the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub page_token: String,
}

/// DataStream contains non-secret GA4 stream identity and display metadata.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DataStream {
    /// Name is properties/{property}/dataStreams/{stream}.
    pub name: String,
    /// DisplayName is the stream name in Analytics Admin.
    pub display_name: String,
    /// Type identifies WEB_DATA_STREAM, IOS_APP_DATA_STREAM, or ANDROID_APP_DATA_STREAM.
    pub r#type: String,
}

/// DataStreamsPage contains one page of property data streams.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DataStreamsPage {
    /// DataStreams are returned stream identities.
    #[serde(deserialize_with = "read_array")]
    pub data_streams: Vec<DataStream>,
    /// NextPageToken is Google's opaque cursor; blank ends pagination.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_page_token: String,
}

fn read_array<'de, D: serde::Deserializer<'de>, T: Deserialize<'de>>(
    d: D,
) -> Result<Vec<T>, D::Error> {
    Ok(Option::<Vec<T>>::deserialize(d)?.unwrap_or_default())
}
