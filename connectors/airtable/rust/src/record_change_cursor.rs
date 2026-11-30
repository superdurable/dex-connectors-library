// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{Rfc3339NanoTimestamp as Timestamp, go_json};
use serde::{Deserialize, Serialize};
use std::time::{Duration, UNIX_EPOCH};

const MILLIS: i128 = 1_000_000;
const SECOND: i128 = 1000 * MILLIS;
const MAX_SEEN: usize = 2000;

#[derive(Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct WireCursor {
    v: i32,
    field_id: String,
    after: String,
    #[serde(skip_serializing_if = "String::is_empty")]
    floor: String,
    #[serde(skip_serializing_if = "String::is_empty")]
    burst: String,
    #[serde(skip_serializing_if = "Vec::is_empty")]
    seen: Vec<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    scan: Option<Scan>,
}
#[derive(Clone, Serialize, Deserialize)]
pub(super) struct Scan {
    pub since: String,
    pub offset: String,
}
pub(super) struct Position {
    field_id: String,
    after: Option<i128>,
    floor: Option<i128>,
    burst: Option<i128>,
    seen: Vec<(String, i128)>,
    pub scan: Option<Scan>,
}
fn truncate(at: i128) -> i128 {
    at.div_euclid(MILLIS) * MILLIS
}
pub(super) fn timestamp(at: i128) -> Option<Timestamp> {
    let absolute = at.unsigned_abs();
    let delta = Duration::new(
        (absolute / SECOND as u128).try_into().ok()?,
        (absolute % SECOND as u128) as u32,
    );
    let system = if at < 0 {
        UNIX_EPOCH.checked_sub(delta)
    } else {
        UNIX_EPOCH.checked_add(delta)
    }?;
    Some(Timestamp::from_system_time_utc(system))
}
fn parse(value: &str) -> Option<Option<i128>> {
    if value.is_empty() {
        return Some(None);
    }
    let parsed = Timestamp::from_wire(value).ok()?;
    Some((!parsed.is_zero()).then(|| parsed.unix_nanoseconds()))
}
fn wire(at: Option<i128>) -> Option<String> {
    match at {
        None => Some(String::new()),
        Some(ns) => Some(timestamp(ns)?.to_string()),
    }
}
impl Position {
    pub fn new(field: &str) -> Self {
        Self {
            field_id: field.into(),
            after: None,
            floor: None,
            burst: None,
            seen: Vec::new(),
            scan: None,
        }
    }
    pub fn decode(token: &str, field: &str) -> Option<Self> {
        let raw: WireCursor = serde_json::from_str(token).ok()?;
        if raw.v != 2 || raw.field_id != field || raw.seen.len() > MAX_SEEN {
            return None;
        }
        let mut pos = Self::new(field);
        pos.after = parse(&raw.after)?;
        pos.floor = parse(&raw.floor)?;
        pos.burst = parse(&raw.burst)?;
        if pos.after.is_none()
            && (!raw.seen.is_empty() || pos.floor.is_some() || pos.burst.is_some())
        {
            return None;
        }
        for pair in raw.seen {
            let (id, delta) = pair.split_once(':')?;
            let delta = delta.parse::<i64>().ok()?;
            if !crate::record_exchange::valid_id(id, "rec") || delta < 0 {
                return None;
            }
            pos.seen
                .push((id.into(), truncate(pos.after?) - i128::from(delta) * MILLIS));
        }
        if let Some(scan) = raw.scan {
            if scan.offset.is_empty() || parse(&scan.since)?.is_none() {
                return None;
            }
            pos.scan = Some(scan);
        }
        Some(pos)
    }
    pub fn encode(&self) -> Option<String> {
        let mut seen = Vec::new();
        for (id, at) in &self.seen {
            seen.push(format!("{id}:{}", (truncate(self.after?) - at) / MILLIS));
        }
        go_json::to_go_json_string(&WireCursor {
            v: 2,
            field_id: self.field_id.clone(),
            after: wire(self.after)?,
            floor: wire(self.floor)?,
            burst: wire(self.burst)?,
            seen,
            scan: self.scan.clone(),
        })
        .ok()
    }
    fn lower_bound(&self) -> Option<i128> {
        self.after
            .map(|at| (at - 5 * SECOND).max(self.floor.unwrap_or(i128::MIN)))
    }
    pub fn since(&self) -> i128 {
        self.lower_bound().map_or(0, |at| truncate(at - SECOND))
    }
    pub fn seed_floor(&mut self, at: i128) {
        self.floor = Some(truncate(at) + MILLIS);
    }
    pub fn delivered(&self, id: &str, at: i128) -> bool {
        self.lower_bound().is_some_and(|lower| at < lower)
            || self
                .seen
                .iter()
                .any(|(seen_id, ms)| seen_id == id && *ms == truncate(at))
    }
    pub fn deliver(&mut self, id: &str, at: i128) {
        if self.burst.is_some_and(|burst| at > burst) {
            self.close_burst();
        }
        self.after = self.after.max(Some(at));
        self.seen.push((id.into(), truncate(at)));
        self.bound();
    }
    pub fn close_burst(&mut self) {
        if let Some(burst) = self.burst.take() {
            self.floor = self.floor.max(Some(burst + MILLIS));
        }
        self.bound();
    }
    fn bound(&mut self) {
        let Some(lower) = self.lower_bound() else {
            return;
        };
        self.seen.retain(|(_, ms)| *ms >= lower);
        if self.seen.len() > MAX_SEEN {
            self.seen.sort_by_key(|(_, ms)| *ms);
            let dropped = self.seen[self.seen.len() - MAX_SEEN - 1].1;
            self.seen.retain(|(_, ms)| *ms > dropped);
            if Some(dropped) < self.after.map(truncate) {
                self.floor = self.floor.max(Some(dropped + MILLIS));
            } else {
                self.burst = self.burst.max(Some(dropped));
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn restores_exact_go_token_and_retains_late_and_tied_changes() {
        let token = r#"{"v":2,"fieldId":"fldModified000001","after":"2026-01-01T00:00:04Z","seen":["recPolicyStandard:3500","recReviewCreated1:0"],"scan":{"since":"2025-12-31T23:59:58Z","offset":"page-two"}}"#;
        let pos = Position::decode(token, "fldModified000001").unwrap();
        assert_eq!(pos.encode().as_deref(), Some(token));
        let late = Timestamp::from_wire("2026-01-01T00:00:00.5Z")
            .unwrap()
            .unix_nanoseconds();
        assert!(pos.delivered("recPolicyStandard", late));
        assert!(!pos.delivered("recReviewCreated1", late));
        assert!(pos.delivered("recOtherRecord001", late - 5 * SECOND));
        assert!(Position::decode(token, "fldOtherField0001").is_none());
        assert!(Position::decode(&token.replace(":3500", ":-1"), "fldModified000001").is_none());
    }
    #[test]
    fn resumes_a_burst_above_the_cursor_limit() {
        let mut pos = Position::new("fldModified000001");
        let at = Timestamp::from_wire("2026-01-01T00:00:00Z")
            .unwrap()
            .unix_nanoseconds();
        for i in 0..2600 {
            let id = format!("rec{i:014}");
            assert!(!pos.delivered(&id, at));
            pos.deliver(&id, at);
        }
        let mut pos = Position::decode(&pos.encode().unwrap(), "fldModified000001").unwrap();
        pos.close_burst();
        assert!(pos.delivered("rec00000000000000", at));
        assert!(!pos.delivered("rec00000000000000", at + MILLIS));
    }
}
