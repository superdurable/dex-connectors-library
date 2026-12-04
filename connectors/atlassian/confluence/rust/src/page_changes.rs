// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, PageChangedTrigger, PageSummary,
    client::{ReadError, Session},
    search::{decode_results, instant, quote_cql_string, valid_cursor, valid_space_key},
};
use chrono::{DateTime, TimeDelta, Utc};
use dex_connectors_sdk::{
    Call, ConnectionRef, FailureKind, Rfc3339NanoTimestamp, ValidationError,
    pollingtrigger::{
        KeyedSnapshotOptions, apply_keyed_snapshot_changes, new_trigger_credential_call,
    },
    projectconfig::poll_cursor::{KeyedSnapshot, KeyedSnapshotEntry, PollCursorState},
    trigger::{TriggerContext, TriggerEvent},
};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, sync::Arc, time::Duration};

const LOOKBACK: TimeDelta = TimeDelta::minutes(10);
const TIME_ZONE_MARGIN: TimeDelta = TimeDelta::hours(12);
const PAGE_SIZE: &str = "100";
const MAXIMUM_RESULTS: usize = 500;
const MAXIMUM_SEED_PAGES: usize = 100;
const SNAPSHOT_OPTIONS: KeyedSnapshotOptions = KeyedSnapshotOptions {
    max_entries: 0,
    keep_values: true,
    evict_least_recently_seen: true,
};

/// Space selection saved by the Confluence picker for one pageChanged binding.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PageChangedTriggerConfiguration {
    /// Numeric ID saved for display. Searches use the space key.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub space_id: String,
    /// Space key such as OPS. Blank watches every visible space.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub space_key: String,
    /// Human-readable space name saved for display.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub space_name: String,
}

impl PageChangedTriggerConfiguration {
    /// Check that a supplied space key has the provider's syntax.
    pub fn validate(&self) -> Result<(), ValidationError> {
        if self.space_key.is_empty() || valid_space_key(&self.space_key) {
            return Ok(());
        }
        Err(ValidationError::new(
            "pageChanged spaceKey must be a Confluence space key such as OPS, without surrounding whitespace",
        ))
    }
}

/// Whether a delivered page version was its first published version.
#[derive(Clone, Copy, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub enum PageChangeKind {
    /// Version one of a page.
    Created,
    /// Version two or later of a page.
    Updated,
}

/// One page's current version as observed by a pageChanged poll.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct PageChangedEvent {
    /// Atlassian Cloud site ID of the page.
    pub cloud_id: String,
    /// Change kind derived from the delivered version number.
    pub change_kind: PageChangeKind,
    /// Metadata for the delivered page version. Use getPage to read its body.
    pub page: PageSummary,
}

pub(crate) struct PageChangeFetcher {
    pub(crate) client: Arc<Client>,
    call: Call<'static>,
    space_key: String,
}

pub(crate) enum FetchError {
    InvalidCursor,
    RateLimited(Duration),
    Provider,
}

pub(crate) struct ChangePage {
    pub(crate) token: String,
    pub(crate) snapshot: KeyedSnapshot,
    pub(crate) events: Vec<TriggerEvent<PageChangedEvent>>,
    pub(crate) more: bool,
}

#[derive(Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct CursorPosition {
    cloud_id: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    space_key: String,
    scanned_through: Rfc3339NanoTimestamp,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    scan: Option<ScanPosition>,
}

#[derive(Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct ScanPosition {
    started_at: Rfc3339NanoTimestamp,
    cql: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    search_cursor: String,
}

#[derive(Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct SeenVersion {
    version_number: i64,
    last_modified_at: Rfc3339NanoTimestamp,
}

struct SearchPage {
    pages: Vec<PageSummary>,
    cursor: String,
}

enum SearchError {
    RejectedCursor,
    Fetch(FetchError),
}

impl PageChangeFetcher {
    pub(crate) fn new(
        client: Arc<Client>,
        connection: &ConnectionRef,
        configuration: PageChangedTriggerConfiguration,
    ) -> Result<Self, ValidationError> {
        configuration.validate()?;
        let call =
            new_trigger_credential_call(connection, &PageChangedTrigger::definition().trigger)?;
        Ok(Self {
            client,
            call,
            space_key: configuration.space_key,
        })
    }

    pub(crate) fn fetch(
        &self,
        context: &TriggerContext,
        state: Option<&PollCursorState>,
    ) -> Result<ChangePage, FetchError> {
        if self.client.needs_site_lookup() {
            self.client
                .poll_quota
                .wait(context)
                .map_err(|_| FetchError::Provider)?;
        }
        let mut session = self
            .client
            .start_session(&self.call)
            .map_err(|error| match error {
                ReadError::Retry(FailureKind::RateLimit, _, delay) => {
                    FetchError::RateLimited(retry_delay(delay))
                }
                _ => FetchError::Provider,
            })?;
        match state {
            Some(state) => self.fetch_next(context, &mut session, state),
            None => self.seed(context, &mut session),
        }
    }

    fn seed(
        &self,
        context: &TriggerContext,
        session: &mut Session,
    ) -> Result<ChangePage, FetchError> {
        let started_at = Rfc3339NanoTimestamp::now_utc();
        let window = window_start(&started_at)?;
        let cql = change_cql(&self.space_key, window);
        let mut cursor = String::new();
        let mut seen = BTreeMap::new();
        for _ in 0..MAXIMUM_SEED_PAGES {
            let search =
                self.search(context, session, &cql, &cursor)
                    .map_err(|error| match error {
                        SearchError::RejectedCursor => FetchError::Provider,
                        SearchError::Fetch(error) => error,
                    })?;
            let complete = search.cursor.is_empty() || search.has_older_than(window);
            for page in search.pages {
                if !modified_before(&page, window) {
                    track_version(&mut seen, &page);
                }
            }
            if complete {
                let position = CursorPosition {
                    cloud_id: session.cloud_id.clone(),
                    space_key: self.space_key.clone(),
                    scanned_through: started_at,
                    scan: None,
                };
                let snapshot = apply_snapshot(None, seen, &[])?;
                return change_page(position, snapshot, Vec::new());
            }
            cursor = search.cursor;
        }
        Err(FetchError::Provider)
    }

    fn fetch_next(
        &self,
        context: &TriggerContext,
        session: &mut Session,
        state: &PollCursorState,
    ) -> Result<ChangePage, FetchError> {
        let mut position: CursorPosition =
            serde_json::from_str(&state.token).map_err(|_| FetchError::InvalidCursor)?;
        if position.cloud_id != session.cloud_id || position.space_key != self.space_key {
            return Err(FetchError::InvalidCursor);
        }
        let window = window_start(&position.scanned_through)?;
        let cql = change_cql(&self.space_key, window);
        let scan = position.scan.get_or_insert_with(|| ScanPosition {
            started_at: Rfc3339NanoTimestamp::now_utc(),
            search_cursor: String::new(),
            cql: cql.clone(),
        });
        if scan.started_at.is_zero()
            || scan.cql != cql
            || (!scan.search_cursor.is_empty() && !valid_cursor(&scan.search_cursor))
        {
            return Err(FetchError::InvalidCursor);
        }
        let previous = state.snapshot.as_ref();
        let search = match self.search(context, session, &scan.cql, &scan.search_cursor) {
            Ok(search) => search,
            Err(SearchError::RejectedCursor) => {
                scan.search_cursor.clear();
                return change_page(position, previous.cloned().unwrap_or_default(), Vec::new());
            }
            Err(SearchError::Fetch(error)) => return Err(error),
        };
        Self::collect_page(position, previous, search, window)
    }

    fn collect_page(
        mut position: CursorPosition,
        previous: Option<&KeyedSnapshot>,
        search: SearchPage,
        window: DateTime<Utc>,
    ) -> Result<ChangePage, FetchError> {
        let complete = search.cursor.is_empty() || search.has_older_than(window);
        let mut upserts = BTreeMap::new();
        let mut events = Vec::new();
        for page in search.pages {
            if modified_before(&page, window)
                || has_seen(previous, &page)
                || upserts
                    .get(&page.id)
                    .is_some_and(|seen: &SeenVersion| seen.version_number >= page.version_number)
            {
                continue;
            }
            track_version(&mut upserts, &page);
            events.push(page_event(&position.cloud_id, page));
        }
        events.reverse();
        let mut expired = Vec::new();
        let scan = position.scan.as_mut().ok_or(FetchError::InvalidCursor)?;
        if complete {
            position.scanned_through = scan.started_at.clone();
            position.scan = None;
            let next_window = window_start(&position.scanned_through)?;
            for entry in previous.into_iter().flat_map(|snapshot| &snapshot.entries) {
                if seen_version(entry).is_none_or(|seen| {
                    instant(&seen.last_modified_at).is_none_or(|time| time < next_window)
                }) {
                    expired.push(entry.key.clone());
                }
            }
        } else {
            scan.search_cursor = search.cursor;
        }
        let snapshot = apply_snapshot(previous, upserts, &expired)?;
        change_page(position, snapshot, events)
    }

    fn search(
        &self,
        context: &TriggerContext,
        session: &mut Session,
        cql: &str,
        cursor: &str,
    ) -> Result<SearchPage, SearchError> {
        self.client
            .poll_quota
            .wait(context)
            .map_err(|_| SearchError::Fetch(FetchError::Provider))?;
        let mut query = form_urlencoded::Serializer::new(String::new());
        query
            .append_pair("cql", cql)
            .append_pair("limit", PAGE_SIZE)
            .append_pair("expand", "space,version");
        if !cursor.is_empty() {
            query.append_pair("cursor", cursor);
        }
        let path = format!("/wiki/rest/api/content/search?{}", query.finish());
        let reply = self
            .client
            .get(&self.call, session, &path)
            .map_err(|_| SearchError::Fetch(FetchError::Provider))?;
        if reply.status == 400 && !cursor.is_empty() {
            return Err(SearchError::RejectedCursor);
        }
        let payload = reply.document.map_err(|error| match error {
            ReadError::Retry(FailureKind::RateLimit, _, delay) => {
                SearchError::Fetch(FetchError::RateLimited(retry_delay(delay)))
            }
            ReadError::Retry(FailureKind::Availability, _, delay)
                if reply.status == 503 && delay > 0.0 =>
            {
                SearchError::Fetch(FetchError::RateLimited(retry_delay(delay)))
            }
            _ => SearchError::Fetch(FetchError::Provider),
        })?;
        if payload["results"]
            .as_array()
            .is_some_and(|results| results.len() > MAXIMUM_RESULTS)
        {
            return Err(SearchError::Fetch(FetchError::Provider));
        }
        let (pages, cursor) =
            decode_results(&payload, None).ok_or(SearchError::Fetch(FetchError::Provider))?;
        if pages
            .iter()
            .any(|page| page.version_number < 1 || page.last_modified_at.is_zero())
        {
            return Err(SearchError::Fetch(FetchError::Provider));
        }
        Ok(SearchPage { pages, cursor })
    }
}

impl SearchPage {
    fn has_older_than(&self, window: DateTime<Utc>) -> bool {
        self.pages.iter().any(|page| modified_before(page, window))
    }
}

fn change_page(
    position: CursorPosition,
    snapshot: KeyedSnapshot,
    events: Vec<TriggerEvent<PageChangedEvent>>,
) -> Result<ChangePage, FetchError> {
    let token = serde_json::to_string(&position).map_err(|_| FetchError::Provider)?;
    Ok(ChangePage {
        token,
        snapshot,
        events,
        more: position.scan.is_some(),
    })
}

fn change_cql(space_key: &str, window: DateTime<Utc>) -> String {
    let mut cql = String::from("type = page");
    if !space_key.is_empty() {
        cql.push_str(" AND space = ");
        cql.push_str(&quote_cql_string(space_key).expect("validated space key"));
    }
    let date = (window - TIME_ZONE_MARGIN).format("%Y-%m-%d %H:%M");
    cql.push_str(&format!(
        " AND lastmodified >= \"{date}\" ORDER BY lastmodified DESC"
    ));
    cql
}

fn window_start(scanned_through: &Rfc3339NanoTimestamp) -> Result<DateTime<Utc>, FetchError> {
    if scanned_through.is_zero() {
        return Err(FetchError::InvalidCursor);
    }
    instant(scanned_through)
        .map(|time| time - LOOKBACK)
        .ok_or(FetchError::InvalidCursor)
}

fn modified_before(page: &PageSummary, window: DateTime<Utc>) -> bool {
    instant(&page.last_modified_at).is_some_and(|time| time < window)
}

fn retry_delay(seconds: f64) -> Duration {
    Duration::try_from_secs_f64(seconds).unwrap_or_default()
}

fn page_event(cloud_id: &str, page: PageSummary) -> TriggerEvent<PageChangedEvent> {
    let key = format!("{cloud_id}\0{}\0{}", page.id, page.version_number);
    let digest = Sha256::digest(key.as_bytes());
    TriggerEvent {
        id: format!("confluence-page-{}", hex_prefix(&digest[..16])),
        occurred_at: page.last_modified_at.to_utc(),
        payload: PageChangedEvent {
            cloud_id: cloud_id.into(),
            change_kind: if page.version_number == 1 {
                PageChangeKind::Created
            } else {
                PageChangeKind::Updated
            },
            page,
        },
    }
}

fn seen_version(entry: &KeyedSnapshotEntry) -> Option<SeenVersion> {
    serde_json::from_slice(entry.value.as_deref()?).ok()
}

fn has_seen(snapshot: Option<&KeyedSnapshot>, page: &PageSummary) -> bool {
    snapshot.is_some_and(|snapshot| {
        snapshot
            .entries
            .binary_search_by(|entry| entry.key.cmp(&page.id))
            .ok()
            .and_then(|index| seen_version(&snapshot.entries[index]))
            .is_some_and(|seen| seen.version_number >= page.version_number)
    })
}

fn track_version(versions: &mut BTreeMap<String, SeenVersion>, page: &PageSummary) {
    if versions
        .get(&page.id)
        .is_none_or(|seen| seen.version_number < page.version_number)
    {
        versions.insert(
            page.id.clone(),
            SeenVersion {
                version_number: page.version_number,
                last_modified_at: page.last_modified_at.to_utc(),
            },
        );
    }
}

fn apply_snapshot(
    previous: Option<&KeyedSnapshot>,
    versions: BTreeMap<String, SeenVersion>,
    expired: &[String],
) -> Result<KeyedSnapshot, FetchError> {
    let entries: Vec<_> = versions
        .into_iter()
        .map(|(key, seen)| {
            let digest = Sha256::digest(format!("{key}\0{}", seen.version_number).as_bytes());
            let value = serde_json::to_vec(&seen).map_err(|_| FetchError::Provider)?;
            Ok(KeyedSnapshotEntry {
                key,
                hash: hex_prefix(&digest[..8]),
                seen: 0,
                value: Some(value),
            })
        })
        .collect::<Result<_, _>>()?;
    apply_keyed_snapshot_changes(previous, &entries, expired, SNAPSHOT_OPTIONS)
        .map_err(|_| FetchError::Provider)
}

fn hex_prefix(bytes: &[u8]) -> String {
    use std::fmt::Write as _;

    let mut text = String::with_capacity(bytes.len() * 2);
    for byte in bytes {
        write!(&mut text, "{byte:02x}").expect("writing to a String cannot fail");
    }
    text
}

#[cfg(test)]
mod tests {
    use super::*;

    const CLOUD: &str = "11223344-a1b2-4b33-8c44-def123456789";

    #[test]
    fn advances_window_and_prunes_old_versions_at_the_end_of_a_scan() {
        let previous_time = timestamp("2026-10-25T09:00:00Z");
        let next_time = timestamp("2026-10-25T09:05:00Z");
        let window = window_start(&previous_time).ok().unwrap();
        let cql = change_cql("OPS", window);
        assert_eq!(
            cql,
            "type = page AND space = \"OPS\" AND lastmodified >= \"2026-10-24 20:50\" ORDER BY lastmodified DESC"
        );
        let position = CursorPosition {
            cloud_id: CLOUD.into(),
            space_key: "OPS".into(),
            scanned_through: previous_time,
            scan: Some(ScanPosition {
                started_at: next_time.clone(),
                cql,
                search_cursor: "current-page".into(),
            }),
        };
        let expired = summary("600001", 3, "2026-10-25T08:52:00Z");
        let edited = summary("600002", 2, "2026-10-25T09:03:00Z");
        let too_old = summary("600003", 1, "2026-10-25T08:49:00Z");
        let mut baseline = BTreeMap::new();
        track_version(&mut baseline, &expired);
        let snapshot = apply_snapshot(None, baseline, &[]).ok().unwrap();
        let result = PageChangeFetcher::collect_page(
            position,
            Some(&snapshot),
            SearchPage {
                pages: vec![edited, too_old],
                cursor: "next-page".into(),
            },
            window,
        )
        .ok()
        .unwrap();

        assert!(!result.more);
        assert_eq!(result.events.len(), 1);
        assert_eq!(
            result.events[0].payload.change_kind,
            PageChangeKind::Updated
        );
        assert_eq!(result.events[0].payload.page.id, "600002");
        assert_eq!(
            result.events[0].id,
            "confluence-page-4ca2f546be7569e083bc559f0e23b4db"
        );
        assert_eq!(result.snapshot.entries.len(), 1);
        assert_eq!(result.snapshot.entries[0].key, "600002");
        let next: CursorPosition = serde_json::from_str(&result.token).unwrap();
        assert_eq!(next.scanned_through, next_time);
        assert!(next.scan.is_none());
    }

    fn timestamp(text: &str) -> Rfc3339NanoTimestamp {
        Rfc3339NanoTimestamp::from_wire(text).unwrap()
    }

    fn summary(id: &str, version_number: i64, modified: &str) -> PageSummary {
        PageSummary {
            id: id.into(),
            title: "Remote work policy".into(),
            status: "current".into(),
            space_id: "98306".into(),
            space_key: "OPS".into(),
            version_number,
            last_modified_at: timestamp(modified),
            web_url: String::new(),
        }
    }
}
