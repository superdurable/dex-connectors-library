// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::provider_fields::GreenhouseFields;
use serde::{Deserialize, Serialize};

/// Identify one candidate visible to the connection.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetCandidateInput {
    /// Positive Harvest candidate identifier.
    pub candidate_id: i64,
}
/// Select the first page by size, or a later page by its opaque cursor.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListCandidatesInput {
    /// Maximum records on the first page, from 1 to 500. Zero uses the provider default.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Opaque cursor from the preceding page. Leave the page size zero when using a cursor.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
}
fn is_zero(number: &i64) -> bool {
    *number == 0
}
/// Candidate identity and names returned by Harvest.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct CandidateProfile {
    /// Positive Harvest candidate identifier.
    pub id: i64,
    /// Given name, or empty when absent.
    pub first_name: String,
    /// Family name, or empty when absent.
    pub last_name: String,
}
/// One page in provider order.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct CandidateProfilesPage {
    /// Selected candidate records.
    pub candidates: Vec<CandidateProfile>,
    /// Opaque cursor for the next page. Empty on the final page.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}
pub(super) fn page_path(input: &ListCandidatesInput) -> Option<String> {
    if !(0..=500).contains(&input.page_size) {
        return None;
    }
    let mut query = url::form_urlencoded::Serializer::new(String::new());
    if input.cursor.is_empty() {
        query.append_pair("fields", "id,first_name,last_name");
        if input.page_size > 0 {
            query.append_pair("per_page", &input.page_size.to_string());
        }
    } else {
        if input.page_size != 0 || input.cursor.len() > 4096 || input.cursor.trim().is_empty() {
            return None;
        }
        query.append_pair("cursor", &input.cursor);
    }
    Some(format!("/candidates?{}", query.finish()))
}
fn profiles(body: &[u8], limit: usize) -> Option<Vec<CandidateProfile>> {
    let rows: Vec<GreenhouseFields> = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    if rows.len() > limit {
        return None;
    }
    rows.into_iter()
        .map(|row| {
            let id = row.optional("id").ok()??;
            if id <= 0 {
                return None;
            }
            Some(CandidateProfile {
                id,
                first_name: row.optional("first_name").ok()?.unwrap_or_default(),
                last_name: row.optional("last_name").ok()?.unwrap_or_default(),
            })
        })
        .collect()
}
pub(super) fn read_candidate(body: &[u8], id: i64) -> Option<Option<CandidateProfile>> {
    let Some(profile) = profiles(body, 1)?.pop() else {
        return Some(None);
    };
    (profile.id == id
        && !(profile.first_name.trim().is_empty() && profile.last_name.trim().is_empty()))
    .then_some(Some(profile))
}
pub(super) fn read_page(body: &[u8], link: &str, base: &str) -> Option<CandidateProfilesPage> {
    Some(CandidateProfilesPage {
        candidates: profiles(body, 500)?,
        next_cursor: next_cursor(link, base)?,
    })
}
fn next_cursor(link: &str, base: &str) -> Option<String> {
    for entry in link.split(',') {
        let mut pieces = entry.split(';');
        let target = pieces.next()?.trim();
        if pieces.next().map(str::trim) != Some("rel=\"next\"") || pieces.next().is_some() {
            continue;
        }
        let target = target.strip_prefix('<')?.strip_suffix('>')?;
        let (endpoint, query) = target.split_once('?')?;
        if endpoint != format!("{base}/candidates") {
            return None;
        }
        let query = query.split('#').next()?;
        let mut cursor = None;
        for (name, value) in url::form_urlencoded::parse(query.as_bytes()) {
            if name != "cursor" {
                return None;
            }
            cursor.get_or_insert(value.into_owned());
        }
        return cursor.filter(|value| !value.is_empty());
    }
    Some(String::new())
}
pub(super) fn link_contains_token(link: &str, token: &str) -> bool {
    link.contains(token)
        || (link.contains('%')
            && url::form_urlencoded::parse(link.as_bytes())
                .any(|(key, value)| key.contains(token) || value.contains(token)))
}
