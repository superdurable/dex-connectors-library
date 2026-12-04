// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    reads::{bounded, is_login, null_as_default},
    transport::RequestFailure,
};
use dex_connectors_sdk::{FailureKind, Receipt, Rfc3339NanoTimestamp};
use serde::Deserialize;

pub(crate) const MAXIMUM_LABELS: usize = 100;
pub(crate) const MAXIMUM_LABEL_BYTES: usize = 256;
pub(crate) const MAXIMUM_TITLE_BYTES: usize = 1024;
pub(crate) const MAXIMUM_LOGIN_BYTES: usize = 100;

pub(crate) fn repository<'a>(
    owner: &'a str,
    name: &'a str,
) -> Result<(&'a str, &'a str), RequestFailure> {
    let owner = owner.trim();
    let name = name.trim();
    if !is_login(owner)
        || !(1..=100).contains(&name.len())
        || matches!(name, "." | "..")
        || !name
            .bytes()
            .all(|byte| byte.is_ascii_alphanumeric() || b"._-".contains(&byte))
    {
        return Err(defect());
    }
    Ok((owner, name))
}

pub(crate) fn request_page(
    size: i64,
    page: i64,
    default_size: i64,
) -> Result<(i64, i64), RequestFailure> {
    let size = if size == 0 { default_size } else { size };
    let page = if page == 0 { 1 } else { page };
    if !(1..=100).contains(&size) || page < 1 {
        return Err(defect());
    }
    Ok((size, page))
}

pub(crate) fn defect() -> RequestFailure {
    RequestFailure::branch("defect", FailureKind::Validation, Receipt::default())
}

pub(crate) fn valid_window(start: &Rfc3339NanoTimestamp, end: &Rfc3339NanoTimestamp) -> bool {
    !start.is_zero() && !end.is_zero() && start.unix_nanoseconds() < end.unix_nanoseconds()
}

pub(crate) fn provider_time(value: &Rfc3339NanoTimestamp) -> String {
    let utc = value.to_utc();
    let wire = utc.as_wire_str();
    if let Some((seconds, _)) = wire.split_once('.') {
        format!("{seconds}Z")
    } else {
        wire.into()
    }
}

pub(crate) fn is_query_text(value: &str, maximum_bytes: usize, allow_spaces: bool) -> bool {
    value.len() <= maximum_bytes
        && !value
            .chars()
            .any(|character| character.is_control() || (!allow_spaces && character.is_whitespace()))
}

pub(crate) fn truncate_characters(mut value: String, maximum: usize) -> (String, bool) {
    if let Some((index, _)) = value.char_indices().nth(maximum) {
        value.truncate(index);
        return (value, true);
    }
    (value, false)
}

pub(crate) fn bounded_names(
    values: impl IntoIterator<Item = String>,
    maximum_bytes: usize,
) -> Vec<String> {
    values
        .into_iter()
        .take(MAXIMUM_LABELS)
        .map(|value| bounded(&value, maximum_bytes))
        .filter(|value| !value.is_empty())
        .collect()
}

#[derive(Default, Deserialize)]
#[serde(default)]
pub(crate) struct AccountRecord {
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) login: String,
}

#[derive(Default, Deserialize)]
#[serde(default)]
pub(crate) struct LabelRecord {
    #[serde(deserialize_with = "null_as_default")]
    pub(crate) name: String,
}

pub(crate) fn next_page<'a>(headers: impl Iterator<Item = &'a str>, page: i64) -> Option<i64> {
    let next = link_relation_page(headers, "next")?;
    (next == 0 || next > page).then_some(next)
}

pub(crate) fn link_relation_page<'a>(
    headers: impl Iterator<Item = &'a str>,
    wanted: &str,
) -> Option<i64> {
    for mut links in headers {
        while let Some((_, start)) = links.split_once('<') {
            let Some((target, rest)) = start.split_once('>') else {
                break;
            };
            let (parameters, remainder) = rest.split_once(',').unwrap_or((rest, ""));
            links = remainder;
            let relation = parameters
                .trim_start()
                .strip_prefix(';')
                .and_then(|value| value.trim_start().strip_prefix("rel=\""))
                .and_then(|value| value.split_once('"').map(|(relation, _)| relation));
            if relation.is_some_and(|value| {
                value
                    .split_whitespace()
                    .any(|token| token.eq_ignore_ascii_case(wanted))
            }) {
                let url = url::Url::parse("https://api.github.com")
                    .ok()?
                    .join(target)
                    .ok()?;
                let next = url
                    .query_pairs()
                    .find(|(key, _)| key == "page")?
                    .1
                    .parse::<i64>()
                    .ok()?;
                return (next > 0).then_some(next);
            }
        }
    }
    Some(0)
}
