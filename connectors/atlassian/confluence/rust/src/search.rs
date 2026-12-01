// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, client::ReadError, generated_definitions::SearchPages};
use chrono::{DateTime, Duration, Utc};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    Rfc3339NanoTimestamp, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::sync::Arc;
use url::{Url, form_urlencoded::Serializer};

const OPERATION: &str = "searchPages";

/// Typed filters combined with AND in a bounded Confluence CQL search.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PageSearchFilter {
    /// Up to 50 space keys.
    pub space_keys: Vec<String>,
    /// A phrase to find in each page title.
    pub title_phrase: String,
    /// Up to 50 labels. A match can carry any of them.
    pub labels: Vec<String>,
    /// Inclusive last-modified lower bound. The connector widens the provider date query.
    pub modified_since: Option<Rfc3339NanoTimestamp>,
    /// One trusted caller-built CQL clause. Quote external values with quote_cql_string.
    pub additional_cql: String,
    /// One of lastModifiedDescending, createdDescending, or titleAscending. Blank sorts by last modification.
    pub order: String,
}

/// Request a bounded page of matching Confluence pages.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchPagesInput {
    /// Filters to send using Confluence CQL.
    pub filter: PageSearchFilter,
    /// Maximum requested page size, 1 to 100. Zero requests 25.
    pub page_size: i32,
    /// Cursor returned by the preceding search. Blank begins the search.
    pub cursor: String,
}

/// Metadata for a matching page.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct PageSummary {
    /// Numeric Confluence page ID.
    pub id: String,
    /// Page title.
    pub title: String,
    /// Current status, if supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub status: String,
    /// Numeric space ID, when valid and present.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub space_id: String,
    /// Confluence space key, when valid and present.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub space_key: String,
    /// Current version number when supplied.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub version_number: i64,
    /// Last modified time. Go zero time indicates that the provider omitted a usable time.
    pub last_modified_at: Rfc3339NanoTimestamp,
    /// HTTPS page link, when supplied.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub web_url: String,
}

/// A page of results and the CQL sent to Confluence.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchPagesOutput {
    /// Exact query submitted to Confluence.
    pub cql: String,
    /// Matching pages, without their bodies.
    pub pages: Vec<PageSummary>,
    /// Continuation cursor. Blank means this is the last page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_cursor: String,
}

/// Searches Confluence Cloud pages.
pub struct SearchPagesOperation(Arc<Client>);

impl Client {
    /// Bind the searchPages Query.
    pub fn search_pages(self: &Arc<Self>) -> SearchPagesOperation {
        SearchPagesOperation(self.clone())
    }
}

/// Bind searchPages to a Dex Step and an Atlassian connection.
pub fn new_search_pages_step<Input>(
    config: QueryStepConfig<Input, SearchPagesOperation>,
) -> Result<QueryStep<Input, SearchPagesOperation>, ValidationError> {
    if config.connection.provider != "atlassian" {
        return Err(ValidationError::new(
            "Confluence connection provider differs",
        ));
    }
    QueryStep::new(config)
}

impl Query for SearchPagesOperation {
    type Input = SearchPagesInput;
    type Output = SearchPagesOutput;

    fn definition(&self) -> QueryDefinition {
        SearchPages::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let (path, cql) = match input.request() {
            Ok(request) => request,
            Err(message) => {
                return ReadError::Branch("defect", FailureKind::Validation, message).attempt(
                    OPERATION,
                    SearchPagesOutput::default(),
                    Receipt::default(),
                );
            }
        };
        let empty = || SearchPagesOutput {
            cql: cql.clone(),
            ..SearchPagesOutput::default()
        };
        let mut session = match self.0.start_session(call) {
            Ok(session) => session,
            Err(error) => return error.attempt(OPERATION, empty(), Receipt::default()),
        };
        let reply = match self.0.get(call, &mut session, &path) {
            Ok(reply) => reply,
            Err(error) => return error.attempt(OPERATION, empty(), Receipt::default()),
        };
        let receipt = reply.receipt();
        let document = match reply.document {
            Ok(document) => document,
            Err(error) => return error.attempt(OPERATION, empty(), receipt),
        };
        match decode_results(&document, input.filter.modified_since.as_ref()) {
            Some((pages, next_cursor)) => QueryAttempt::branch(
                "searched",
                SearchPagesOutput {
                    cql,
                    pages,
                    next_cursor,
                },
                receipt,
                None,
            ),
            None => ReadError::malformed().attempt(OPERATION, empty(), receipt),
        }
    }
}

impl SearchPagesInput {
    fn request(&self) -> Result<(String, String), &'static str> {
        let cql = self.filter.cql()?;
        let size = match self.page_size {
            0 => 25,
            value @ 1..=100 => value,
            _ => return Err("pageSize must be between 1 and 100"),
        };
        let cursor = self.cursor.trim();
        if !cursor.is_empty() && !valid_cursor(cursor) {
            return Err("Invalid Confluence search cursor");
        }
        let mut query = Serializer::new(String::new());
        query
            .append_pair("cql", &cql)
            .append_pair("limit", &size.to_string())
            .append_pair("expand", "space,version");
        if !cursor.is_empty() {
            query.append_pair("cursor", cursor);
        }
        Ok((
            format!("/wiki/rest/api/content/search?{}", query.finish()),
            cql,
        ))
    }
}

impl PageSearchFilter {
    /// Build the CQL, escaping typed values and checking the caller-built clause.
    pub fn cql(&self) -> Result<String, &'static str> {
        let mut clauses = vec!["type = page".to_owned()];
        for (field, values, is_valid) in [
            (
                "space",
                &self.space_keys,
                valid_space_key as fn(&str) -> bool,
            ),
            ("label", &self.labels, valid_label),
        ] {
            if values.is_empty() {
                continue;
            }
            if values.len() > 50 {
                return Err("A Confluence filter accepts up to 50 values");
            }
            let literals = values
                .iter()
                .map(|value| {
                    let value = value.trim();
                    if !is_valid(value) {
                        return Err("Invalid Confluence space key or label");
                    }
                    quote_cql_string(value)
                })
                .collect::<Result<Vec<_>, _>>()?;
            clauses.push(format!("{field} in ({})", literals.join(", ")));
        }
        let phrase = self.title_phrase.trim();
        if !phrase.is_empty() {
            clauses.push(format!("title ~ {}", quote_cql_string(&quote(phrase))?));
        }
        if let Some(modified_since) = &self.modified_since {
            if modified_since.is_zero() {
                return Err("modifiedSince must be a time");
            }
            let bound = instant(modified_since)
                .and_then(|time| time.checked_sub_signed(Duration::hours(12)))
                .ok_or("Invalid modifiedSince time")?;
            clauses.push(format!("lastmodified >= \"{}\"", bound.format("%Y-%m-%d")));
        }
        let additional = self.additional_cql.trim();
        if !additional.is_empty() {
            validate_additional_cql(additional)?;
            clauses.push(format!("({additional})"));
        }
        let order = match self.order.as_str() {
            "" | "lastModifiedDescending" => "lastmodified DESC",
            "createdDescending" => "created DESC",
            "titleAscending" => "title ASC",
            _ => return Err("Invalid Confluence sort order"),
        };
        Ok(format!("{} ORDER BY {order}", clauses.join(" AND ")))
    }
}

/// Quote an external value as one CQL literal. Reject controls and more than 1,024 characters.
pub fn quote_cql_string(value: &str) -> Result<String, &'static str> {
    if value.chars().count() > 1024 || value.bytes().any(is_control) {
        return Err("Invalid Confluence CQL value");
    }
    Ok(quote(value))
}

fn quote(value: &str) -> String {
    format!("\"{}\"", value.replace('\\', "\\\\").replace('"', "\\\""))
}

fn validate_additional_cql(value: &str) -> Result<(), &'static str> {
    if value.chars().count() > 4096 || value.bytes().any(is_control) {
        return Err("Invalid additional CQL");
    }
    let mut syntax = String::new();
    let mut depth = 0;
    let mut quote = None;
    let mut escaped = false;
    for character in value.chars() {
        if let Some(delimiter) = quote {
            if escaped {
                escaped = false;
            } else if character == '\\' {
                escaped = true;
            } else if character == delimiter {
                quote = None;
            }
            syntax.push(' ');
            continue;
        }
        match character {
            '\'' | '"' => {
                quote = Some(character);
                syntax.push(' ');
            }
            '(' => {
                depth += 1;
                syntax.push(character);
            }
            ')' if depth == 0 => return Err("Unbalanced additional CQL"),
            ')' => {
                depth -= 1;
                syntax.push(character);
            }
            _ => syntax.push(character),
        }
    }
    let syntax = syntax.to_ascii_lowercase();
    let word = |byte: u8| byte.is_ascii_alphanumeric() || byte == b'_';
    let order_by = syntax.match_indices("order").any(|(index, token)| {
        let rest = &syntax[index + token.len()..];
        let argument = rest.trim_start_matches(|c: char| c.is_ascii_whitespace());
        (index == 0 || !word(syntax.as_bytes()[index - 1]))
            && argument.len() < rest.len()
            && argument
                .strip_prefix("by")
                .is_some_and(|tail| tail.bytes().next().is_none_or(|byte| !word(byte)))
    });
    if quote.is_some() || depth != 0 || order_by {
        return Err("additionalCql must be balanced and cannot contain ORDER BY");
    }
    Ok(())
}

pub(crate) fn decode_results(
    value: &Value,
    modified_since: Option<&Rfc3339NanoTimestamp>,
) -> Option<(Vec<PageSummary>, String)> {
    let object = value.as_object()?;
    let links = object.get("_links").unwrap_or(&Value::Null);
    let site = text(&links["base"])?;
    let next = text(&links["next"])?;
    let cursor = if next.is_empty() {
        String::new()
    } else {
        let target = Url::parse("https://api.atlassian.com")
            .ok()?
            .join(next)
            .ok()?;
        let cursor = target
            .query_pairs()
            .find(|(name, _)| name == "cursor")?
            .1
            .into_owned();
        if !valid_cursor(&cursor) {
            return None;
        }
        cursor
    };
    let mut pages = Vec::new();
    if let Some(rows) = object.get("results").filter(|results| !results.is_null()) {
        for row in rows.as_array()? {
            if row.is_null() || text(&row["type"])? != "page" {
                continue;
            }
            let id = text(&row["id"])?;
            let title = text(&row["title"])?;
            if !valid_id(id) || title.is_empty() {
                return None;
            }
            let space_id = row["space"]["id"]
                .as_str()
                .map(str::to_owned)
                .or_else(|| row["space"]["id"].as_number().map(ToString::to_string))
                .unwrap_or_default();
            let space_key = text(&row["space"]["key"])?;
            let version = match &row["version"]["number"] {
                Value::Null => 0,
                number => number.as_i64()?,
            };
            let last_modified_at =
                Rfc3339NanoTimestamp::from_wire(text(&row["version"]["when"])?).unwrap_or_default();
            if modified_since.is_some_and(|bound| {
                !last_modified_at.is_zero()
                    && last_modified_at.unix_nanoseconds() < bound.unix_nanoseconds()
            }) {
                continue;
            }
            pages.push(PageSummary {
                id: id.into(),
                title: title.into(),
                status: text(&row["status"])?.into(),
                space_id: if valid_id(&space_id) {
                    space_id
                } else {
                    String::new()
                },
                space_key: if valid_space_key(space_key) {
                    space_key.into()
                } else {
                    String::new()
                },
                version_number: version,
                last_modified_at,
                web_url: web_url(site, text(&row["_links"]["webui"])?),
            });
        }
    }
    Some((pages, cursor))
}

pub(crate) fn web_url(base: &str, path: &str) -> String {
    if !base.starts_with("https://")
        || !path.starts_with('/')
        || !path.bytes().all(|byte| byte.is_ascii_graphic())
    {
        return String::new();
    }
    if !Url::parse(base).is_ok_and(|url| {
        url.host().is_some()
            && url.username().is_empty()
            && url.password().is_none()
            && url.query().is_none()
            && url.fragment().is_none()
    }) {
        return String::new();
    }
    let target = format!("{}{path}", base.trim_end_matches('/'));
    if target.len() <= 2048 {
        target
    } else {
        String::new()
    }
}

fn text(value: &Value) -> Option<&str> {
    if value.is_null() {
        Some("")
    } else {
        value.as_str()
    }
}

pub(crate) fn instant(time: &Rfc3339NanoTimestamp) -> Option<DateTime<Utc>> {
    let nanos = time.unix_nanoseconds();
    DateTime::from_timestamp(
        nanos.div_euclid(1_000_000_000).try_into().ok()?,
        nanos.rem_euclid(1_000_000_000) as u32,
    )
}

pub(crate) fn valid_space_key(value: &str) -> bool {
    let key = value.strip_prefix('~').unwrap_or(value);
    (1..=255).contains(&key.len())
        && key
            .bytes()
            .all(|byte| byte.is_ascii_alphanumeric() || matches!(byte, b'_' | b'-'))
}

fn valid_label(value: &str) -> bool {
    !value.is_empty()
        && value.chars().count() <= 255
        && !value.contains([' ', '\t', '\r', '\n', ','])
}

pub(crate) fn valid_id(value: &str) -> bool {
    !value.is_empty()
        && !value.starts_with('0')
        && value.len() <= 19
        && value.bytes().all(|byte| byte.is_ascii_digit())
}

pub(crate) fn valid_cursor(value: &str) -> bool {
    (1..=4096).contains(&value.len()) && value.bytes().all(|byte| byte.is_ascii_graphic())
}

fn is_control(byte: u8) -> bool {
    byte < b' ' || byte == 0x7f
}
fn is_zero(number: &i64) -> bool {
    *number == 0
}
