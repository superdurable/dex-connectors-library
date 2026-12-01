// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions,
    reads::{bounded, decode, is_login, null_as_default, require_provider, safe_url},
    transport::ReadFailure,
};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    Rfc3339NanoTimestamp, ValidationError,
};
use serde::{Deserialize, Serialize};
use std::sync::Arc;

const LIST: &str = "listReleases";

/// A single bounded page of GitHub releases.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListReleasesInput {
    /// GitHub login that owns the repository.
    pub owner: String,
    /// Repository name without the owner.
    pub repository: String,
    /// One-based page number. Zero selects the first page.
    pub page: i64,
    /// Number of entries per page, between 1 and 100. Zero selects 30.
    pub page_size: i64,
    /// Unicode characters retained in a release body, up to 16,384. Zero selects 4,000.
    pub max_body_characters: i64,
}

/// One page of releases in provider order.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ReleasePage {
    /// Releases visible to the authorized account, including drafts and prereleases when returned.
    pub releases: Vec<Release>,
    /// Next page number or zero on the final page.
    pub next_page: i64,
}

/// Stable release identity and bounded release metadata.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Release {
    /// Stable provider release ID.
    pub id: i64,
    /// Release tag.
    pub tag_name: String,
    /// Optional release title.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub name: String,
    /// Public web URL, when available.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// Bounded release notes.
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub body: String,
    /// Whether release notes were shortened.
    pub body_truncated: bool,
    /// Whether the release is a draft.
    pub is_draft: bool,
    /// Whether the release is marked as a prerelease.
    pub is_prerelease: bool,
    /// UTC release creation time.
    pub created_at: Rfc3339NanoTimestamp,
    /// UTC publication time when present.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub published_at: Option<Rfc3339NanoTimestamp>,
}

impl Client {
    /// Bind the Query that reads one page of repository releases.
    pub fn list_releases(self: &Arc<Self>) -> ListReleasesOperation {
        ListReleasesOperation(self.clone())
    }
}

/// Read a bounded page of repository releases.
pub struct ListReleasesOperation(Arc<Client>);

impl Query for ListReleasesOperation {
    type Input = ListReleasesInput;
    type Output = ReleasePage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListReleases::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.page(call, input) {
            Ok((result, receipt)) => QueryAttempt::branch("listed", result, receipt, None),
            Err(failure) => failure.attempt(LIST),
        }
    }
}

impl ListReleasesOperation {
    fn page(
        &self,
        call: &Call<'_>,
        input: &ListReleasesInput,
    ) -> Result<(ReleasePage, Receipt), ReadFailure> {
        let owner = input.owner.trim();
        let repository = input.repository.trim();
        let page = if input.page == 0 { 1 } else { input.page };
        let size = if input.page_size == 0 {
            30
        } else {
            input.page_size
        };
        let body_limit = if input.max_body_characters == 0 {
            4000
        } else {
            input.max_body_characters
        };
        if !is_login(owner)
            || !(1..=100).contains(&repository.len())
            || matches!(repository, "." | "..")
            || !repository
                .bytes()
                .all(|byte| byte.is_ascii_alphanumeric() || b"._-".contains(&byte))
            || page < 1
            || !(1..=100).contains(&size)
            || !(1..=16384).contains(&body_limit)
        {
            return Err(ReadFailure::branch(
                "defect",
                FailureKind::Validation,
                Receipt::default(),
            ));
        }
        let mut keys = self.0.resolve(call)?;
        let response = self.0.get(
            call,
            &mut keys,
            &format!("/repos/{owner}/{repository}/releases"),
            [("page", page.to_string()), ("per_page", size.to_string())],
        )?;
        let receipt = response.receipt();
        self.0.classify(&response, receipt.clone())?;
        response.public_scopes(receipt.clone())?;
        let rows: Vec<ReleaseRecord> = decode(&response.body, &receipt)?;
        if rows.len() > size as usize {
            return Err(ReadFailure::malformed(receipt));
        }
        let releases = rows
            .into_iter()
            .map(|release| release.output(body_limit as usize))
            .collect::<Option<Vec<_>>>()
            .ok_or_else(|| ReadFailure::malformed(receipt.clone()))?;
        let next_page = next_page(response.header("Link"), page)
            .ok_or_else(|| ReadFailure::malformed(receipt.clone()))?;
        Ok((
            ReleasePage {
                releases,
                next_page,
            },
            receipt,
        ))
    }
}

/// Build a typed release page Query Step.
pub fn new_list_releases_step<I>(
    config: QueryStepConfig<I, ListReleasesOperation>,
) -> Result<QueryStep<I, ListReleasesOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct ReleaseRecord {
    #[serde(deserialize_with = "null_as_default")]
    id: i64,
    #[serde(deserialize_with = "null_as_default")]
    tag_name: String,
    #[serde(deserialize_with = "null_as_default")]
    name: String,
    #[serde(deserialize_with = "null_as_default")]
    html_url: String,
    #[serde(deserialize_with = "null_as_default")]
    body: String,
    #[serde(deserialize_with = "null_as_default")]
    draft: bool,
    #[serde(deserialize_with = "null_as_default")]
    prerelease: bool,
    created_at: Option<Rfc3339NanoTimestamp>,
    published_at: Option<Rfc3339NanoTimestamp>,
}

impl ReleaseRecord {
    fn output(self, body_limit: usize) -> Option<Release> {
        let created = self
            .created_at
            .filter(|value| value != &Rfc3339NanoTimestamp::zero())?;
        if self.id <= 0
            || self.tag_name.is_empty()
            || self.tag_name.len() > 255
            || self
                .tag_name
                .chars()
                .any(|character| character.is_whitespace() || character.is_control())
            || !self.draft
                && self
                    .published_at
                    .as_ref()
                    .is_none_or(|value| value == &Rfc3339NanoTimestamp::zero())
        {
            return None;
        }
        let (body, body_truncated) = match self.body.char_indices().nth(body_limit) {
            Some((index, _)) => (self.body[..index].to_owned(), true),
            None => (self.body, false),
        };
        Some(Release {
            id: self.id,
            tag_name: self.tag_name,
            name: bounded(&self.name, 1024),
            url: safe_url(&self.html_url),
            body,
            body_truncated,
            is_draft: self.draft,
            is_prerelease: self.prerelease,
            created_at: created.to_utc(),
            published_at: self.published_at.map(|value| value.to_utc()),
        })
    }
}

fn next_page(header: &str, page: i64) -> Option<i64> {
    let mut links = header;
    while let Some((_, start)) = links.split_once('<') {
        let (target, rest) = start.split_once('>')?;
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
                .any(|token| token.eq_ignore_ascii_case("next"))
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
            return (next > page).then_some(next);
        }
    }
    Some(0)
}
