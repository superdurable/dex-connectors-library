// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Record,
    list_records::decode_page,
    record_change_cursor::{Position, Scan, timestamp},
    record_exchange::valid_id,
};
use dex_connectors_sdk::{
    ConnectionRef, FailureKind, Rfc3339NanoTimestamp as Timestamp, ValidationError,
    pollingtrigger::new_trigger_credential_call,
    trigger::{TriggerContext, TriggerEvent, TriggerRef},
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{
    sync::{Arc, Mutex},
    time::Duration,
};

/// Stable IDs and optional display names saved by the recordChanged pickers.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct RecordChangedTriggerConfiguration {
    /// Base containing the watched table.
    pub base_id: String,
    /// Base display name at selection time.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub base_name: String,
    /// Table ID, retained across renames.
    pub table_id: String,
    /// Table display name at selection time.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub table_name: String,
    /// Stable ID of the Last modified time field.
    pub field_id: String,
    /// Field display name at selection time.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub field_name: String,
}
impl RecordChangedTriggerConfiguration {
    /// Validate all three IDs before starting the poller.
    pub fn validate(&self) -> Result<(), ValidationError> {
        if valid_id(&self.base_id, "app")
            && valid_id(&self.table_id, "tbl")
            && valid_id(&self.field_id, "fld")
        {
            Ok(())
        } else {
            Err(ValidationError::new(
                "Invalid Airtable recordChanged base, table or field ID",
            ))
        }
    }
}
/// One change observed through the watched Last modified time field.
#[derive(Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct RecordChangedEvent {
    /// Watched base.
    pub base_id: String,
    /// Watched table.
    pub table_id: String,
    /// Modification time in UTC, retaining nanosecond precision.
    pub last_modified_time: Timestamp,
    /// True when the modification and creation times differ by at most one second.
    pub is_created_record: bool,
    /// Changed record with cells keyed by field name.
    pub record: Record,
}
pub(super) struct RecordChangeFetcher {
    pub client: Arc<Client>,
    pub connection: ConnectionRef,
    pub configuration: RecordChangedTriggerConfiguration,
    pub field_name: Mutex<String>,
}
#[derive(Debug)]
pub(super) enum FetchError {
    InvalidCursor,
    RateLimited(Duration),
    ExpiredOffset,
    Failed,
}
pub(super) struct ChangePage {
    pub token: String,
    pub events: Vec<TriggerEvent<RecordChangedEvent>>,
    pub more: bool,
}
impl RecordChangeFetcher {
    pub fn fetch(
        &self,
        context: &TriggerContext,
        token: Option<&str>,
    ) -> Result<ChangePage, FetchError> {
        let field = &self.configuration.field_id;
        let seed = token.is_none();
        let mut pos = match token {
            Some(t) => Position::decode(t, field).ok_or(FetchError::InvalidCursor)?,
            None => Position::new(field),
        };
        let mut field_name = self.field_name.lock().map_err(|_| FetchError::Failed)?;
        if field_name.is_empty() {
            *field_name = self.resolve_name(context)?;
        }
        let mut since = match &pos.scan {
            Some(scan) => Timestamp::from_wire(&scan.since)
                .map_err(|_| FetchError::InvalidCursor)?
                .unix_nanoseconds(),
            None => pos.since(),
        };
        let mut restarted = false;
        for _ in 0..20 {
            let offset = pos.scan.as_ref().map_or("", |scan| scan.offset.as_str());
            let bound = timestamp(since).ok_or(FetchError::InvalidCursor)?;
            let formatted = format!(
                "{}.{:03}Z",
                &bound.as_wire_str()[..19],
                since.div_euclid(1_000_000).rem_euclid(1000)
            );
            let mut request = json!({"pageSize":self.client.poll_page_size,"filterByFormula":format!("IS_AFTER({{{field}}}, DATETIME_PARSE(\"{formatted}\"))"),"sort":[{"field":field,"direction":if seed{"desc"}else{"asc"}}]});
            if !offset.is_empty() {
                request["offset"] = json!(offset);
            }
            let path = format!(
                "/v0/{}/{}/listRecords",
                self.configuration.base_id, self.configuration.table_id
            );
            let body = match self.exchange(
                context,
                "POST",
                path,
                Some(request.to_string().into_bytes()),
            ) {
                Err(FetchError::ExpiredOffset) if !offset.is_empty() && !restarted => {
                    restarted = true;
                    pos.scan = None;
                    since = pos.since();
                    continue;
                }
                other => other?,
            };
            let page = decode_page(&body, self.client.poll_page_size, String::new())
                .ok_or(FetchError::Failed)?;
            let mut records = Vec::with_capacity(page.records.len());
            for record in page.records {
                let Some(cell) = record.fields.get(field_name.as_str()) else {
                    field_name.clear();
                    return Err(FetchError::Failed);
                };
                let at = serde_json::from_str::<Timestamp>(cell.get())
                    .map_err(|_| FetchError::Failed)?
                    .to_utc();
                records.push((record, at));
            }
            if seed
                && !page.offset.is_empty()
                && let Some(oldest) = records.iter().map(|(_, at)| at.unix_nanoseconds()).min()
            {
                pos.seed_floor(oldest);
            }
            let mut events = Vec::new();
            for (record, at) in records {
                let ns = at.unix_nanoseconds();
                if !seed && pos.delivered(&record.id, ns) {
                    continue;
                }
                pos.deliver(&record.id, ns);
                if !seed {
                    let stamp = at.as_wire_str()[..19].replace(['-', ':'], "");
                    events.push(TriggerEvent {
                        id: format!("{}-{stamp}{:09}Z", record.id, ns.rem_euclid(1_000_000_000)),
                        occurred_at: at.clone(),
                        payload: RecordChangedEvent {
                            base_id: self.configuration.base_id.clone(),
                            table_id: self.configuration.table_id.clone(),
                            last_modified_time: at,
                            is_created_record: ns.abs_diff(record.created_time.unix_nanoseconds())
                                <= 1_000_000_000,
                            record,
                        },
                    });
                }
            }
            let more = !seed && !page.offset.is_empty();
            if more {
                pos.scan = Some(Scan {
                    since: bound.to_string(),
                    offset: page.offset,
                });
            } else if !seed {
                pos.scan = None;
                pos.close_burst();
            }
            if !more || !events.is_empty() {
                return Ok(ChangePage {
                    events,
                    more,
                    token: pos.encode().ok_or(FetchError::Failed)?,
                });
            }
        }
        Ok(ChangePage {
            events: Vec::new(),
            more: true,
            token: pos.encode().ok_or(FetchError::Failed)?,
        })
    }
    fn resolve_name(&self, context: &TriggerContext) -> Result<String, FetchError> {
        let path = format!("/v0/meta/bases/{}/tables", self.configuration.base_id);
        let schema: Value = serde_json::from_slice(&self.exchange(context, "GET", path, None)?)
            .map_err(|_| FetchError::Failed)?;
        let table = schema["tables"]
            .as_array()
            .and_then(|v| {
                v.iter()
                    .find(|row| row["id"] == self.configuration.table_id)
            })
            .ok_or(FetchError::Failed)?;
        let field = table["fields"]
            .as_array()
            .and_then(|v| {
                v.iter()
                    .find(|row| row["id"] == self.configuration.field_id)
            })
            .ok_or(FetchError::Failed)?;
        let result = &field["options"]["result"];
        if field["type"] != "lastModifiedTime"
            || (!result.is_null() && result["type"] != "dateTime")
        {
            return Err(FetchError::Failed);
        }
        field["name"]
            .as_str()
            .filter(|s| !s.is_empty())
            .map(str::to_owned)
            .ok_or(FetchError::Failed)
    }
    fn exchange(
        &self,
        context: &TriggerContext,
        method: &str,
        path: String,
        body: Option<Vec<u8>>,
    ) -> Result<Vec<u8>, FetchError> {
        self.client
            .poll_quota
            .wait(context)
            .map_err(|_| FetchError::Failed)?;
        let call = new_trigger_credential_call(
            &self.connection,
            &TriggerRef::new("airtable", "recordChanged"),
        )
        .map_err(|_| FetchError::Failed)?;
        self.client
            .exchange_table(&call, method, &self.configuration.base_id, path, "", body)
            .map_err(|e| {
                if e.kind == FailureKind::RateLimit {
                    FetchError::RateLimited(
                        Duration::try_from_secs_f64(e.delay)
                            .unwrap_or(Duration::MAX)
                            .min(Duration::from_nanos(i64::MAX as u64)),
                    )
                } else if e.kind == FailureKind::NotFound && e.branch == "providerRejected" {
                    FetchError::ExpiredOffset
                } else {
                    FetchError::Failed
                }
            })
    }
}
