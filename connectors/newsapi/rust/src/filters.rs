// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{GetTopHeadlinesInput, ListSourcesInput, SearchArticlesInput};
use chrono::{DateTime, NaiveDate, NaiveDateTime, Utc};
use form_urlencoded::Serializer;
use std::collections::BTreeMap;

const LANGUAGES: &[&str] = &[
    "ar", "de", "en", "es", "fr", "he", "it", "nl", "no", "pt", "ru", "sv", "ud", "zh",
];
const CATEGORIES: &[&str] = &[
    "business",
    "entertainment",
    "general",
    "health",
    "science",
    "sports",
    "technology",
];

#[derive(Default)]
struct Filters(BTreeMap<&'static str, String>);
impl Filters {
    fn put(&mut self, key: &'static str, value: &str) {
        if !value.is_empty() {
            self.0.insert(key, value.into());
        }
    }
    fn choice(&mut self, key: &'static str, value: &str, choices: &[&str]) -> Option<()> {
        if !value.is_empty() && !choices.contains(&value) {
            return None;
        }
        self.put(key, value);
        Some(())
    }
    fn pagination(&mut self, page: i64, size: i64) -> Option<()> {
        if page < 0 || !(0..=100).contains(&size) {
            return None;
        }
        if page != 0 {
            self.0.insert("page", page.to_string());
        }
        if size != 0 {
            self.0.insert("pageSize", size.to_string());
        }
        Some(())
    }
    fn location(country: &str, category: &str) -> Option<Self> {
        if !country.is_empty() && (country.len() != 2 || country != country.to_lowercase()) {
            return None;
        }
        let mut query = Self::default();
        query.put("country", country);
        query.choice("category", category, CATEGORIES)?;
        Some(query)
    }
    fn path(self, endpoint: &str) -> String {
        if self.0.is_empty() {
            return endpoint.into();
        }
        let query = Serializer::new(String::new()).extend_pairs(self.0).finish();
        format!("{endpoint}?{query}")
    }
}

fn valid_source(id: &str) -> bool {
    let lower_digit = |c: u8| c.is_ascii_lowercase() || c.is_ascii_digit();
    !id.is_empty()
        && id.len() <= 100
        && lower_digit(id.as_bytes()[0])
        && id.bytes().all(|c| lower_digit(c) || c == b'-')
}
fn valid_domain(domain: &str) -> bool {
    let bytes = domain.as_bytes();
    !bytes.is_empty()
        && bytes.len() <= 253
        && bytes[0].is_ascii_alphanumeric()
        && bytes[bytes.len() - 1].is_ascii_alphanumeric()
        && bytes
            .iter()
            .all(|c| c.is_ascii_alphanumeric() || matches!(c, b'-' | b'.'))
}
fn search_time(value: &str) -> Option<DateTime<Utc>> {
    if value.len() == 10 {
        return Some(
            NaiveDate::parse_from_str(value, "%Y-%m-%d")
                .ok()?
                .and_hms_opt(0, 0, 0)?
                .and_utc(),
        );
    }
    if value.as_bytes().get(10) != Some(&b'T') || value.len() < 19 {
        return None;
    }
    let value = value.replace(',', ".");
    DateTime::parse_from_rfc3339(&value)
        .ok()
        .map(|x| x.with_timezone(&Utc))
        .or_else(|| {
            NaiveDateTime::parse_from_str(&value, "%Y-%m-%dT%H:%M:%S%.f")
                .ok()
                .map(|x| x.and_utc())
        })
}
pub(super) fn search(input: &SearchArticlesInput) -> Option<String> {
    if input.query.chars().count() > 500
        || (input.query.trim().is_empty() && input.sources.is_empty() && input.domains.is_empty())
        || input.sources.len() > 20
        || !input.sources.iter().all(|v| valid_source(v))
        || !input
            .domains
            .iter()
            .chain(&input.exclude_domains)
            .all(|v| valid_domain(v))
        || !input
            .search_in
            .iter()
            .all(|v| matches!(v.as_str(), "title" | "description" | "content"))
    {
        return None;
    }
    let mut filters = Filters::default();
    if !input.query.trim().is_empty() {
        filters.put("q", &input.query);
    }
    filters.put("sources", &input.sources.join(","));
    filters.put("domains", &input.domains.join(","));
    filters.put("excludeDomains", &input.exclude_domains.join(","));
    filters.put("searchIn", &input.search_in.join(","));
    let from = if input.from.is_empty() {
        None
    } else {
        Some(search_time(&input.from)?)
    };
    if !input.to.is_empty() {
        let to = search_time(&input.to)?;
        if from.is_some_and(|t| t > to) {
            return None;
        }
    }
    filters.put("from", &input.from);
    filters.put("to", &input.to);
    filters.choice("language", &input.language, LANGUAGES)?;
    filters.choice(
        "sortBy",
        &input.sort_by,
        &["publishedAt", "relevancy", "popularity"],
    )?;
    filters.pagination(input.page, input.page_size)?;
    Some(filters.path("/everything"))
}
pub(super) fn headlines(input: &GetTopHeadlinesInput) -> Option<String> {
    let mut filters = Filters::location(&input.country, &input.category)?;
    if !input.sources.is_empty() {
        if !filters.0.is_empty()
            || input.sources.len() > 20
            || !input.sources.iter().all(|v| valid_source(v))
        {
            return None;
        }
        filters.put("sources", &input.sources.join(","));
    }
    if input.query.len() > 500 || (filters.0.is_empty() && input.query.trim().is_empty()) {
        return None;
    }
    filters.put("q", &input.query);
    filters.pagination(input.page, input.page_size)?;
    Some(filters.path("/top-headlines"))
}
pub(super) fn sources(input: &ListSourcesInput) -> Option<String> {
    let mut filters = Filters::location(&input.country, &input.category)?;
    filters.choice("language", &input.language, LANGUAGES)?;
    Some(filters.path("/top-headlines/sources"))
}
