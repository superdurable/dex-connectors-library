// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Page,
    client::READ_TIMEOUT,
    database_query::QueryPage,
    records::{cursor, parse_id},
    row_trigger::PollQuota,
};
use base64::{Engine, engine::general_purpose::URL_SAFE_NO_PAD};
use dex_connectors_sdk::{
    Call, ConnectionRef, FailureKind, Rfc3339NanoTimestamp as Timestamp, ValidationError,
    pollingtrigger::{PollSchedule, new_trigger_credential_call},
    trigger::{TriggerContext, TriggerEvent, TriggerRef},
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    collections::{BTreeMap, BTreeSet},
    sync::Arc,
    time::{Duration, UNIX_EPOCH},
};

pub(crate) const TRIGGER: &str = "databaseRowChanged";
const LOOKBACK_NS: i128 = 120_000_000_000;
const MAX_SEED_PAGES: usize = 20;
const MAX_SEEN_ROWS: usize = 2000;
const MAX_SEEN_BYTES: usize = 48 << 10;

/// Configuration saved by the Notion data source picker for one Trigger binding.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct DatabaseRowChangedTriggerConfiguration {
    /// Notion data source ID or link. Changing it reseeds the binding.
    pub data_source_id: String,
    /// Display name of the selected data source.
    pub data_source_name: String,
}

impl DatabaseRowChangedTriggerConfiguration {
    /// Validate the picked Notion data source ID.
    pub fn validate(&self) -> Result<(), ValidationError> {
        self.watched_id().map(|_| ())
    }

    fn watched_id(&self) -> Result<String, ValidationError> {
        parse_id(&self.data_source_id).ok_or_else(|| {
            ValidationError::new("Pick a watched Notion data source in Dex Web or supply its ID")
        })
    }
}

/// Change inferred from the row's timestamps.
#[derive(Clone, Debug, Deserialize, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub enum DatabaseRowChangeKind {
    /// The row's creation and last-edit timestamps are equal.
    Created,
    /// The last-edit timestamp differs from the creation timestamp.
    Updated,
}

/// One visible row version from the watched source.
#[derive(Clone, Debug, Deserialize, PartialEq, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct DatabaseRowChangedEvent {
    /// Watched data source's canonical ID.
    pub data_source_id: String,
    /// The change inferred from provider timestamps.
    pub change_kind: DatabaseRowChangeKind,
    /// Row and property values returned by Notion.
    pub row: Page,
}

pub(crate) struct RowChangeFetcher {
    client: Arc<Client>,
    call: Call<'static>,
    data_source_id: String,
    quota: Arc<PollQuota>,
    schedule: PollSchedule,
}

#[derive(Debug)]
pub(crate) enum FetchError {
    InvalidCursor,
    StaleStartCursor,
    RateLimited(Duration),
    Provider,
    Cancelled,
}

pub(crate) struct ChangePage {
    pub(crate) token: String,
    pub(crate) more: bool,
    pub(crate) events: Vec<TriggerEvent<DatabaseRowChangedEvent>>,
}

impl RowChangeFetcher {
    pub(crate) fn new(
        client: Arc<Client>,
        connection: &ConnectionRef,
        configuration: &DatabaseRowChangedTriggerConfiguration,
        quota: Arc<PollQuota>,
        schedule: PollSchedule,
    ) -> Result<Self, ValidationError> {
        let data_source_id = configuration.watched_id()?;
        let call = new_trigger_credential_call(connection, &TriggerRef::new("notion", TRIGGER))?;
        Ok(Self {
            client,
            call,
            data_source_id,
            quota,
            schedule,
        })
    }

    pub(crate) fn seed(&self, context: &TriggerContext) -> Result<ChangePage, FetchError> {
        let newest = self.query(context, None, "", 1)?;
        let high_water = newest
            .rows
            .first()
            .map_or_else(|| timestamp_at(LOOKBACK_NS), |row| row.edited.clone());
        let from = timestamp_at(high_water.unix_nanoseconds() - LOOKBACK_NS);
        let mut position = RowCursor::new(&self.data_source_id, high_water);
        let mut seen = SeenRows::default();
        let mut start = String::new();
        for _ in 0..MAX_SEED_PAGES {
            let page = self.query(context, Some(&from), &start, self.client.poll_page_size)?;
            for row in page.rows {
                seen.add(&row.edited, row_key(&row.page.id));
                position.observe(&row.edited);
            }
            if page.next_cursor.is_empty() {
                break;
            }
            start = page.next_cursor;
        }
        position.seen = seen.groups(&position.high_water);
        position.page(Vec::new())
    }

    pub(crate) fn fetch(
        &self,
        context: &TriggerContext,
        token: &str,
    ) -> Result<ChangePage, FetchError> {
        let mut position = RowCursor::read(token, &self.data_source_id)?;
        let from = if position.start_cursor.is_empty() {
            None
        } else {
            position.query_from.clone()
        }
        .unwrap_or_else(|| timestamp_at(position.high_water.unix_nanoseconds() - LOOKBACK_NS));
        let page = match self.query(
            context,
            Some(&from),
            &position.start_cursor,
            self.client.poll_page_size,
        ) {
            Ok(page) => page,
            Err(FetchError::StaleStartCursor) => {
                position.start_cursor.clear();
                position.query_from = None;
                let mut page = position.page(Vec::new())?;
                page.more = true;
                return Ok(page);
            }
            Err(error) => return Err(error),
        };
        let mut events = Vec::new();
        let mut seen = SeenRows::restore(&position.seen);
        for row in page.rows {
            if row.edited.unix_nanoseconds() < from.unix_nanoseconds()
                || !seen.add(&row.edited, row_key(&row.page.id))
            {
                continue;
            }
            position.observe(&row.edited);
            if !row.page.in_trash {
                events.push(row.event(&self.data_source_id));
            }
        }
        position.start_cursor = page.next_cursor;
        position.query_from = (!position.start_cursor.is_empty()).then_some(from);
        position.seen = seen.groups(&position.high_water);
        position.page(events)
    }

    fn query(
        &self,
        context: &TriggerContext,
        from: Option<&Timestamp>,
        start_cursor: &str,
        page_size: usize,
    ) -> Result<QueriedRows, FetchError> {
        self.quota.request(context, &self.schedule, || {
            let session = self
                .client
                .open(&self.call)
                .map_err(|_| FetchError::Provider)?;
            let body = query_body(from, start_cursor, page_size);
            let (response, problem) = session
                .send(
                    "POST",
                    &format!("/data_sources/{}/query", self.data_source_id),
                    [],
                    Some(body),
                    READ_TIMEOUT,
                )
                .map_err(|_| FetchError::Provider)?;
            if !start_cursor.is_empty()
                && response.status == 400
                && response.error_code("/code") == "validation_error"
            {
                return Err(FetchError::StaleStartCursor);
            }
            let result = session
                .classify_read(response, problem)
                .map_err(|failure| {
                    failure
                        .retry_after(FailureKind::RateLimit)
                        .map(|delay| FetchError::RateLimited(Duration::from_secs_f64(delay)))
                        .unwrap_or(FetchError::Provider)
                })?;
            QueriedRows::decode(&result.body, page_size)
        })
    }
}

#[derive(Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct RowCursor {
    #[serde(rename = "v")]
    version: u8,
    data_source_id: String,
    high_water: Timestamp,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    query_from: Option<Timestamp>,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    start_cursor: String,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    seen: Vec<SeenGroup>,
}

impl RowCursor {
    fn new(data_source_id: &str, high_water: Timestamp) -> Self {
        Self {
            version: 1,
            data_source_id: data_source_id.into(),
            high_water,
            query_from: None,
            start_cursor: String::new(),
            seen: Vec::new(),
        }
    }

    fn read(token: &str, data_source_id: &str) -> Result<Self, FetchError> {
        let cursor: Self = serde_json::from_str(token).map_err(|_| FetchError::InvalidCursor)?;
        if cursor.version != 1
            || cursor.data_source_id != data_source_id
            || cursor.high_water.is_zero()
        {
            return Err(FetchError::InvalidCursor);
        }
        if cursor.seen.iter().flat_map(|group| &group.rows).any(|key| {
            key.len() != 16
                || !key
                    .bytes()
                    .all(|byte| byte.is_ascii_alphanumeric() || matches!(byte, b'-' | b'_'))
        }) {
            return Err(FetchError::InvalidCursor);
        }
        Ok(cursor)
    }

    fn observe(&mut self, edited: &Timestamp) {
        if edited.unix_nanoseconds() > self.high_water.unix_nanoseconds() {
            self.high_water = edited.clone();
        }
    }

    fn page(
        self,
        events: Vec<TriggerEvent<DatabaseRowChangedEvent>>,
    ) -> Result<ChangePage, FetchError> {
        let token = serde_json::to_string(&self).map_err(|_| FetchError::Provider)?;
        Ok(ChangePage {
            token,
            more: !self.start_cursor.is_empty(),
            events,
        })
    }
}

#[derive(Deserialize, Serialize)]
struct SeenGroup {
    at: Timestamp,
    rows: Vec<String>,
}

#[derive(Default)]
struct SeenRows(BTreeMap<i128, BTreeSet<String>>);

impl SeenRows {
    fn restore(groups: &[SeenGroup]) -> Self {
        let mut seen = Self::default();
        for group in groups {
            seen.0
                .entry(group.at.unix_nanoseconds())
                .or_default()
                .extend(group.rows.iter().cloned());
        }
        seen
    }

    fn add(&mut self, edited: &Timestamp, key: String) -> bool {
        self.0
            .entry(edited.unix_nanoseconds())
            .or_default()
            .insert(key)
    }

    fn groups(self, high_water: &Timestamp) -> Vec<SeenGroup> {
        let lower_bound = high_water.unix_nanoseconds() - LOOKBACK_NS;
        let mut groups = Vec::new();
        let mut remaining = MAX_SEEN_ROWS;
        let mut bytes = MAX_SEEN_BYTES;
        for (time, keys) in self
            .0
            .into_iter()
            .rev()
            .take_while(|(time, _)| *time >= lower_bound)
        {
            let at = timestamp_at(time);
            let group_bytes = r#"{"at":"","rows":[]},"#.len() + at.as_wire_str().len();
            let key_bytes = 19;
            let fitting = remaining.min(bytes.saturating_sub(group_bytes) / key_bytes);
            if fitting == 0 {
                break;
            }
            let rows: Vec<_> = keys.into_iter().take(fitting).collect();
            remaining -= rows.len();
            bytes -= group_bytes + rows.len() * key_bytes;
            groups.push(SeenGroup { at, rows });
        }
        groups.reverse();
        groups
    }
}

struct QueriedRows {
    rows: Vec<QueriedRow>,
    next_cursor: String,
}

impl QueriedRows {
    fn decode(body: &[u8], page_size: usize) -> Result<Self, FetchError> {
        let page = serde_json::from_slice::<Option<QueryPage>>(body)
            .map_err(|_| FetchError::Provider)?
            .unwrap_or_default();
        if page.results.len() > page_size {
            return Err(FetchError::Provider);
        }
        let next =
            cursor(page.next_cursor.as_deref().unwrap_or_default()).ok_or(FetchError::Provider)?;
        let rows = page
            .results
            .into_iter()
            .map(|record| {
                let page = record.output().ok_or(FetchError::Provider)?;
                let edited = Timestamp::from_wire(&page.last_edited_time)
                    .map_err(|_| FetchError::Provider)?;
                Ok(QueriedRow {
                    page,
                    edited: edited.to_utc(),
                })
            })
            .collect::<Result<Vec<_>, _>>()?;
        Ok(Self {
            rows,
            next_cursor: if page.has_more {
                next.into()
            } else {
                String::new()
            },
        })
    }
}

struct QueriedRow {
    page: Page,
    edited: Timestamp,
}

impl QueriedRow {
    fn event(self, data_source_id: &str) -> TriggerEvent<DatabaseRowChangedEvent> {
        let created = Timestamp::from_wire(&self.page.created_time);
        let change_kind = if created
            .is_ok_and(|created| created.unix_nanoseconds() == self.edited.unix_nanoseconds())
        {
            DatabaseRowChangeKind::Created
        } else {
            DatabaseRowChangeKind::Updated
        };
        let digest =
            Sha256::digest([data_source_id, &self.page.id, self.edited.as_wire_str()].join("\0"));
        let mut id = String::from("notion-row-");
        use std::fmt::Write as _;
        for byte in &digest[..16] {
            write!(id, "{byte:02x}").expect("writing to a String");
        }
        TriggerEvent {
            id,
            occurred_at: self.edited,
            payload: DatabaseRowChangedEvent {
                data_source_id: data_source_id.into(),
                change_kind,
                row: self.page,
            },
        }
    }
}

fn row_key(row_id: &str) -> String {
    URL_SAFE_NO_PAD.encode(&Sha256::digest(row_id.as_bytes())[..12])
}

fn timestamp_at(nanos: i128) -> Timestamp {
    let magnitude = nanos.unsigned_abs();
    let delta = Duration::new(
        (magnitude / 1_000_000_000) as u64,
        (magnitude % 1_000_000_000) as u32,
    );
    Timestamp::from_system_time_utc(if nanos < 0 {
        UNIX_EPOCH - delta
    } else {
        UNIX_EPOCH + delta
    })
}

fn query_body(from: Option<&Timestamp>, start_cursor: &str, page_size: usize) -> Value {
    let direction = if from.is_none() {
        "descending"
    } else {
        "ascending"
    };
    let mut body = json!({
        "page_size": page_size,
        "result_type": "page",
        "sorts": [{"timestamp": "last_edited_time", "direction": direction}]
    });
    if !start_cursor.is_empty() {
        body["start_cursor"] = json!(start_cursor);
    }
    if let Some(from) = from {
        body["filter"] = json!({
            "timestamp": "last_edited_time",
            "last_edited_time": {"on_or_after": from.as_wire_str()}
        });
    }
    body
}

#[cfg(test)]
mod tests {
    use super::*;
    use dex_connectors_sdk::{
        SecretString, StaticCredentialProvider,
        providerhttp::{
            ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
            ProviderHttpTransport, ResponseHeaders,
        },
    };
    use std::{
        collections::{HashMap, VecDeque},
        io::Cursor,
        sync::Mutex,
        time::SystemTime,
    };

    const SOURCE: &str = "2a4d6f80-1b3c-4d5e-8f70-112233445566";
    const ROW: &str = "1f3c9a2e-5b7d-4e8a-9c01-23456789abcd";
    const LATE_ROW: &str = "1f3c9a2e-5b7d-4e8a-9c01-23456789abce";

    struct Exchange {
        expected: Value,
        status: u16,
        body: Value,
        retry_after: Option<&'static str>,
    }

    #[derive(Default)]
    struct Provider(Mutex<VecDeque<Exchange>>);

    impl Provider {
        fn expect(&self, expected: Value, body: Value) {
            self.0.lock().unwrap().push_back(Exchange {
                expected,
                status: 200,
                body,
                retry_after: None,
            });
        }
    }

    impl ProviderHttpTransport for Provider {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            assert_eq!(request.method, "POST");
            assert_eq!(
                request.url,
                format!("https://api.notion.com/v1/data_sources/{SOURCE}/query")
            );
            let exchange = self
                .0
                .lock()
                .unwrap()
                .pop_front()
                .expect("expected Notion request");
            assert_eq!(
                serde_json::from_slice::<Value>(&request.body).unwrap(),
                exchange.expected
            );
            let headers = exchange
                .retry_after
                .map(|delay| vec![("Retry-After".into(), delay.into())])
                .unwrap_or_default();
            Ok(ProviderHttpResponse::new(
                exchange.status,
                ResponseHeaders::new(headers),
                Box::new(Cursor::new(exchange.body.to_string().into_bytes())),
            ))
        }
    }

    fn fetcher(provider: &Arc<Provider>) -> RowChangeFetcher {
        let connection = ConnectionRef::new("notion", "rows");
        let credentials = crate::Credentials {
            api_token: SecretString::new("ntn_fixture_row_trigger"),
        };
        let client = Client::with_http_client(
            crate::Config {
                poll_page_size: 2,
                ..Default::default()
            },
            Arc::new(StaticCredentialProvider::new(HashMap::from([(
                connection.clone(),
                credentials,
            )]))),
            ProviderHttpClient::with_transport(provider.clone(), Duration::from_secs(1)).unwrap(),
            SystemTime::now,
        )
        .unwrap();
        RowChangeFetcher::new(
            Arc::new(client),
            &connection,
            &DatabaseRowChangedTriggerConfiguration {
                data_source_id: SOURCE.into(),
                ..Default::default()
            },
            Arc::default(),
            PollSchedule::new(Duration::from_secs(5)).resolve().unwrap(),
        )
        .unwrap()
    }

    fn row(id: &str, created: &str, edited: &str, trashed: bool) -> Value {
        json!({"object":"page","id":id,"created_time":created,"last_edited_time":edited,"in_trash":trashed})
    }

    fn ascending(from: &str, start: &str) -> Value {
        let mut body = json!({
            "page_size": 2,
            "result_type":"page",
            "sorts":[{"timestamp":"last_edited_time","direction":"ascending"}],
            "filter":{"timestamp":"last_edited_time","last_edited_time":{"on_or_after":from}},
        });
        if !start.is_empty() {
            body["start_cursor"] = json!(start);
        }
        body
    }

    #[test]
    fn baselines_existing_rows_and_emits_a_late_row_with_a_distinct_stable_id() {
        let provider = Arc::new(Provider::default());
        let fetcher = fetcher(&provider);
        let context = TriggerContext::new();
        let old = row(ROW, "2026-11-02T09:10:00Z", "2026-11-02T09:10:00Z", false);
        provider.expect(json!({"page_size":1,"result_type":"page","sorts":[{"timestamp":"last_edited_time","direction":"descending"}]}),
                        json!({"results":[old]}));
        provider.expect(
            ascending("2026-11-02T09:08:00Z", ""),
            json!({"results":[old]}),
        );
        let seed = fetcher.seed(&context).unwrap();
        assert!(seed.events.is_empty());
        let seed_token: Value = serde_json::from_str(&seed.token).unwrap();
        assert_eq!(seed_token["seen"][0]["rows"][0], "rs9UdiJFhNK-7JPc");
        let updated = row(
            ROW,
            "2026-11-02T09:10:00Z",
            "2026-11-02T01:12:00-08:00",
            false,
        );
        provider.expect(
            ascending("2026-11-02T09:08:00Z", ""),
            json!({"results":[old, updated]}),
        );
        let first = fetcher.fetch(&context, &seed.token).unwrap();
        assert_eq!(first.events.len(), 1);
        assert_eq!(
            first.events[0].payload.change_kind,
            DatabaseRowChangeKind::Updated
        );
        assert_eq!(
            first.events[0].occurred_at.as_wire_str(),
            "2026-11-02T09:12:00Z"
        );
        assert_eq!(
            first.events[0].id,
            "notion-row-ef9c2615541f35f099be1a749b1a1cca"
        );
        let late = row(
            LATE_ROW,
            "2026-11-02T09:11:00Z",
            "2026-11-02T09:11:00Z",
            false,
        );
        provider.expect(
            ascending("2026-11-02T09:10:00Z", ""),
            json!({"results":[late, updated]}),
        );
        let next = fetcher.fetch(&context, &first.token).unwrap();
        assert_eq!(next.events.len(), 1);
        assert_eq!(next.events[0].payload.row.id, LATE_ROW);
        assert_eq!(
            next.events[0].payload.change_kind,
            DatabaseRowChangeKind::Created
        );
        provider.expect(
            ascending("2026-11-02T09:10:00Z", ""),
            json!({"results":[late, updated]}),
        );
        assert!(
            fetcher
                .fetch(&context, &next.token)
                .unwrap()
                .events
                .is_empty()
        );
        assert!(provider.0.lock().unwrap().is_empty());
    }

    #[test]
    fn handles_wrong_source_rate_limits_and_trashed_rows() {
        let provider = Arc::new(Provider::default());
        let fetcher = fetcher(&provider);
        let context = TriggerContext::new();
        assert!(matches!(
            fetcher.fetch(&context, "not json"),
            Err(FetchError::InvalidCursor)
        ));
        let from = "1970-01-01T00:00:00Z";
        let token = RowCursor::new(SOURCE, timestamp_at(LOOKBACK_NS))
            .page(Vec::new())
            .unwrap()
            .token;
        let wrong_source = token.replace(SOURCE, ROW);
        assert!(matches!(
            fetcher.fetch(&context, &wrong_source),
            Err(FetchError::InvalidCursor)
        ));
        let removed = row(ROW, "2026-11-02T09:10:00Z", "2026-11-02T09:12:00Z", true);
        provider.expect(ascending(from, ""), json!({"results":[removed]}));
        assert!(fetcher.fetch(&context, &token).unwrap().events.is_empty());
        provider.0.lock().unwrap().push_back(Exchange {
            expected: ascending(from, ""),
            status: 529,
            body: json!({}),
            retry_after: Some("7"),
        });
        assert!(
            matches!(fetcher.fetch(&context, &token), Err(FetchError::RateLimited(delay)) if delay == Duration::from_secs(7))
        );
        context.cancellation().cancel();
        assert!(matches!(
            fetcher.fetch(&context, &token),
            Err(FetchError::Cancelled)
        ));
        assert!(provider.0.lock().unwrap().is_empty());
    }

    #[test]
    fn cursor_retains_recent_rows_within_the_shared_go_token_budget() {
        let current = Timestamp::from_wire("2026-11-02T09:12:00Z").unwrap();
        let high_water = current.unix_nanoseconds();
        let mut seen = SeenRows::default();
        for index in 0..2500 {
            seen.add(&current, row_key(&format!("row-{index}")));
        }
        assert_eq!(seen.groups(&current)[0].rows.len(), MAX_SEEN_ROWS);
        let mut seen = SeenRows::default();
        for index in 0..2500 {
            seen.add(
                &timestamp_at(high_water - i128::from(index) * 10_000_000),
                row_key(&format!("row-{index}")),
            );
        }
        let mut position = RowCursor::new(SOURCE, current.clone());
        position.seen = seen.groups(&current);
        assert_eq!(position.seen.last().unwrap().at, current);
        assert!(position.page(Vec::new()).unwrap().token.len() < 64 << 10);
    }
}
