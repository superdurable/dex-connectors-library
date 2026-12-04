// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

/// TrackEventInput identifies one stable event across Dex retries.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct TrackEventInput {
    /// Event is the Mixpanel event name.
    #[serde(rename = "event")]
    pub event: String,
    /// DistinctID identifies the associated user and must remain stable across retries.
    #[serde(rename = "distinctID")]
    pub distinct_id: String,
    /// Time is the event's Unix timestamp in seconds and must remain stable across retries.
    #[serde(rename = "time")]
    pub time: i64,
    /// Properties contains optional non-secret string properties.
    #[serde(
        rename = "properties",
        skip_serializing_if = "std::collections::BTreeMap::is_empty"
    )]
    pub properties: std::collections::BTreeMap<String, String>,
}
/// EventImportResult confirms Mixpanel accepted one event for ingestion.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct EventImportResult {
    /// Imported means the strict import response accepted the single event.
    #[serde(rename = "imported")]
    pub imported: bool,
}
/// ExportEventsInput selects a bounded raw event export.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct ExportEventsInput {
    /// FromDate is the inclusive YYYY-MM-DD start date.
    #[serde(rename = "fromDate")]
    pub from_date: String,
    /// ToDate is the inclusive YYYY-MM-DD end date.
    #[serde(rename = "toDate")]
    pub to_date: String,
    /// Limit is the maximum number of raw events, from 1 through 100.
    #[serde(rename = "limit")]
    pub limit: i64,
}
/// ExportedEvent contains only non-secret identity fields from one raw event.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct ExportedEvent {
    /// Event is the event name.
    #[serde(rename = "event")]
    pub event: String,
    /// DistinctID identifies the user.
    #[serde(rename = "distinctID")]
    pub distinct_id: String,
    /// Time is the Unix event timestamp in seconds.
    #[serde(rename = "time")]
    pub time: i64,
    /// InsertID is the provider's deduplication ID.
    #[serde(rename = "insertID")]
    pub insert_id: String,
}
/// ExportedEvents is a bounded raw event batch; raw exports can include duplicates.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct ExportedEvents {
    /// Events contains at most the requested limit, without arbitrary properties.
    #[serde(rename = "events")]
    pub events: Vec<ExportedEvent>,
}
/// QueryProfilesInput selects a user profile by its distinct ID.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct QueryProfilesInput {
    /// DistinctID is the user identity in Mixpanel.
    #[serde(rename = "distinctID")]
    pub distinct_id: String,
}
/// QueriedProfiles contains only identities, never arbitrary profile properties.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct QueriedProfiles {
    /// DistinctIDs contains the matching profile identities.
    #[serde(rename = "distinctIDs")]
    pub distinct_ids: Vec<String>,
}
/// ListSavedCohortsInput bounds the number of saved cohorts returned to a Flow.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct ListSavedCohortsInput {
    /// Limit is the maximum number of cohorts, from 1 through 1000.
    #[serde(rename = "limit")]
    pub limit: i64,
}
/// SavedCohort contains non-secret metadata about a saved cohort.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct SavedCohort {
    /// ID is the Mixpanel cohort identifier.
    #[serde(rename = "id")]
    pub id: i64,
    /// Name is the cohort display name.
    #[serde(rename = "name")]
    pub name: String,
    /// Count is the current approximate member count.
    #[serde(rename = "count")]
    pub count: i64,
}
/// SavedCohorts contains a bounded list of saved cohort metadata.
#[derive(Clone, Default, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct SavedCohorts {
    /// Cohorts are returned in Mixpanel's order.
    #[serde(rename = "cohorts")]
    pub cohorts: Vec<SavedCohort>,
}
