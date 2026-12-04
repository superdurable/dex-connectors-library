// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::queries::escape_component;
use std::collections::BTreeMap;

pub(super) fn segment(value: &str) -> Option<String> {
    (!value.trim().is_empty()).then(|| escape_component(value, false))
}

pub(super) fn cursors(
    limit: i64,
    after: &str,
    before: &str,
) -> Option<BTreeMap<&'static str, String>> {
    if !(0..=100).contains(&limit) || (!after.is_empty() && !before.is_empty()) {
        return None;
    }
    let mut values = BTreeMap::from([("after", after.to_owned()), ("before", before.to_owned())]);
    if limit != 0 {
        values.insert("limit", limit.to_string());
    }
    Some(values)
}

pub(super) fn append(mut path: String, values: BTreeMap<&str, String>) -> String {
    let query = values
        .into_iter()
        .filter(|(_, value)| !value.is_empty())
        .map(|(name, value)| format!("{name}={}", escape_component(&value, true)))
        .collect::<Vec<_>>()
        .join("&");
    if !query.is_empty() {
        path.push('?');
        path.push_str(&query);
    }
    path
}
