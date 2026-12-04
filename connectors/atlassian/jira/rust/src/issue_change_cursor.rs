// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{
    Deserialize, Deserializer, Serialize,
    de::{MapAccess, Visitor},
};
use std::{cmp::Reverse, collections::BTreeMap, fmt};

pub(crate) const LOOKBACK_MS: i64 = 120_000;
const MAXIMUM_VERSIONS: usize = 1000;

#[derive(Default, Serialize)]
#[serde(rename_all = "camelCase")]
pub(crate) struct IssueChangeCursor {
    pub(crate) cloud_id: String,
    #[serde(skip_serializing_if = "String::is_empty")]
    pub(crate) project: String,
    pub(crate) updated_through: i64,
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub(crate) seen_versions: Vec<String>,
    #[serde(skip_serializing_if = "String::is_empty")]
    pub(crate) page_token: String,
    #[serde(skip_serializing_if = "is_zero")]
    pub(crate) search_minutes: i64,
    #[serde(skip_serializing_if = "is_zero")]
    pub(crate) search_started_at: i64,
    #[serde(skip_serializing_if = "is_zero")]
    pub(crate) search_floor: i64,
}

impl IssueChangeCursor {
    pub(crate) fn decode(token: &str) -> Option<Self> {
        let position: Self = serde_json::from_str(token).ok()?;
        if position.cloud_id.is_empty() || position.updated_through <= 0 {
            return None;
        }
        if !position.page_token.is_empty()
            && (position.search_minutes < 1
                || position.search_started_at <= 0
                || position.search_floor <= 0)
        {
            return None;
        }
        Some(position)
    }

    pub(crate) fn encode(&self) -> Result<String, serde_json::Error> {
        let encoded = serde_json::to_string(self)?;
        // Match Go's JSON escape rules for the same stored cursor.
        Ok(encoded
            .replace('<', "\\u003c")
            .replace('>', "\\u003e")
            .replace('&', "\\u0026")
            .replace('\u{2028}', "\\u2028")
            .replace('\u{2029}', "\\u2029"))
    }
}

impl<'de> Deserialize<'de> for IssueChangeCursor {
    fn deserialize<D: Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        struct CursorVisitor;
        impl<'de> Visitor<'de> for CursorVisitor {
            type Value = IssueChangeCursor;

            fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
                formatter.write_str("a Jira issue polling cursor")
            }

            fn visit_map<M: MapAccess<'de>>(self, mut map: M) -> Result<Self::Value, M::Error> {
                // Go accepts case-insensitive field names and keeps the last non-null scalar.
                let mut cursor = IssueChangeCursor::default();
                while let Some(field) = map.next_key::<String>()? {
                    match field.to_ascii_lowercase().as_str() {
                        "cloudid" => read_scalar(&mut map, &mut cursor.cloud_id)?,
                        "project" => read_scalar(&mut map, &mut cursor.project)?,
                        "updatedthrough" => read_scalar(&mut map, &mut cursor.updated_through)?,
                        "seenversions" => {
                            cursor.seen_versions = map
                                .next_value::<Option<Vec<Option<String>>>>()?
                                .unwrap_or_default()
                                .into_iter()
                                .map(Option::unwrap_or_default)
                                .collect();
                        }
                        "pagetoken" => read_scalar(&mut map, &mut cursor.page_token)?,
                        "searchminutes" => read_scalar(&mut map, &mut cursor.search_minutes)?,
                        "searchstartedat" => read_scalar(&mut map, &mut cursor.search_started_at)?,
                        "searchfloor" => read_scalar(&mut map, &mut cursor.search_floor)?,
                        _ => {
                            map.next_value::<serde::de::IgnoredAny>()?;
                        }
                    }
                }
                Ok(cursor)
            }
        }
        deserializer.deserialize_map(CursorVisitor)
    }
}

pub(crate) struct IssueVersion {
    pub(crate) issue_id: String,
    pub(crate) updated_ms: i64,
}

impl IssueVersion {
    pub(crate) fn key(&self) -> String {
        format!("{}@{}", self.issue_id, self.updated_ms)
    }
}

pub(crate) fn recent_versions(
    previous: &[String],
    delivered: &[IssueVersion],
    updated_through: i64,
) -> Vec<String> {
    let threshold = updated_through.saturating_sub(LOOKBACK_MS);
    let mut by_key = BTreeMap::new();
    for entry in previous {
        if let Some((id, millis)) = entry.rsplit_once('@')
            && !id.is_empty()
            && let Ok(millis) = millis.parse::<i64>()
            && millis >= threshold
        {
            by_key.insert(entry.clone(), millis);
        }
    }
    for version in delivered
        .iter()
        .filter(|version| version.updated_ms >= threshold)
    {
        by_key.insert(version.key(), version.updated_ms);
    }
    let mut kept: Vec<_> = by_key.into_iter().collect();
    kept.sort_by(|(left_key, left_ms), (right_key, right_ms)| {
        (Reverse(*left_ms), left_key).cmp(&(Reverse(*right_ms), right_key))
    });
    kept.truncate(MAXIMUM_VERSIONS);
    let mut keys: Vec<_> = kept.into_iter().map(|(key, _)| key).collect();
    keys.sort();
    keys
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}

fn read_scalar<'de, T: Deserialize<'de>, M: MapAccess<'de>>(
    map: &mut M,
    destination: &mut T,
) -> Result<(), M::Error> {
    if let Some(value) = map.next_value()? {
        *destination = value;
    }
    Ok(())
}
