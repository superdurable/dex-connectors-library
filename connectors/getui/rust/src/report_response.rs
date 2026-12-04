// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::GetDailyPushReportOutput;
use serde::{
    Deserialize, Deserializer,
    de::{MapAccess, Visitor},
};
use serde_json::value::RawValue;
use std::collections::BTreeMap;

pub(crate) struct DailyReportToken {
    pub(crate) value: String,
    pub(crate) expires_at: i64,
}
impl DailyReportToken {
    pub(crate) fn valid_at(&self, millis: i64) -> bool {
        millis.saturating_add(60_000) < self.expires_at
    }
}
struct Fields(Vec<(String, Box<RawValue>)>);
impl<'de> Deserialize<'de> for Fields {
    fn deserialize<D: Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct Members;
        impl<'de> Visitor<'de> for Members {
            type Value = Fields;
            fn expecting(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
                f.write_str("a Getui response object")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut map: A) -> Result<Fields, A::Error> {
                let mut pairs = Vec::new();
                while let Some(member) = map.next_entry()? {
                    pairs.push(member);
                }
                Ok(Fields(pairs))
            }
        }
        decoder.deserialize_map(Members)
    }
}

fn fields(raw: &RawValue) -> Option<Fields> {
    if raw.get() == "null" {
        Some(Fields(Vec::new()))
    } else {
        serde_json::from_str(raw.get()).ok()
    }
}
fn integer(raw: &RawValue) -> Option<Option<i64>> {
    if raw.get() == "null" {
        Some(None)
    } else {
        Some(Some(raw.get().parse().ok()?))
    }
}
fn key(name: &str) -> String {
    name.chars()
        .map(|c| match c {
            'ſ' => 's',
            'K' => 'k',
            other => other.to_ascii_lowercase(),
        })
        .collect()
}

pub(crate) fn auth(bytes: &[u8]) -> Option<(i64, String, String)> {
    let doc: Fields = serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()?;
    let (mut code, mut token, mut expiry) = (None, String::new(), String::new());
    for (name, raw) in doc.0 {
        match key(&name).as_str() {
            "code" => code = integer(&raw)?,
            "data" => {
                for (field, value) in fields(&raw)?.0 {
                    if value.get() == "null" {
                        continue;
                    }
                    match key(&field).as_str() {
                        "token" => token = serde_json::from_str(value.get()).ok()?,
                        "expire_time" => expiry = serde_json::from_str(value.get()).ok()?,
                        _ => {}
                    }
                }
            }
            _ => {}
        }
    }
    Some((code?, token, expiry))
}

pub(crate) fn report(bytes: &[u8], date: &str) -> Option<(i64, Option<GetDailyPushReportOutput>)> {
    let doc: Fields = serde_json::from_str(&String::from_utf8_lossy(bytes)).ok()?;
    let mut code = None;
    let mut days = BTreeMap::new();
    for (name, raw) in doc.0 {
        match key(&name).as_str() {
            "code" => code = integer(&raw)?,
            "data" if raw.get() == "null" => days.clear(),
            "data" => {
                for (day, entry) in fields(&raw)?.0 {
                    let mut totals = BTreeMap::new();
                    for (name, total) in fields(&entry)?.0 {
                        if key(&name) == "total" {
                            for (name, count) in fields(&total)?.0 {
                                let name = key(&name);
                                if matches!(
                                    name.as_str(),
                                    "request_num"
                                        | "msg_num"
                                        | "target_num"
                                        | "receive_num"
                                        | "display_num"
                                        | "click_num"
                                ) {
                                    totals.insert(name, integer(&count)?);
                                }
                            }
                        }
                    }
                    days.insert(day, totals);
                }
            }
            _ => {}
        }
    }
    let output = (|| {
        if days.len() != 1 {
            return None;
        }
        let totals = days.get(date)?;
        let count =
            |name: &str, min: i64| totals.get(name).copied().flatten().filter(|v| *v >= min);
        Some(GetDailyPushReportOutput {
            date: date.into(),
            request_count: count("request_num", 0)?,
            eligible_message_count: count("msg_num", 0)?,
            sent_count: count("target_num", 0)?,
            received_count: count("receive_num", 0)?,
            displayed_count: count("display_num", -1)?,
            clicked_count: count("click_num", 0)?,
        })
    })();
    Some((code?, output))
}
