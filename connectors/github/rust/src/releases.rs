// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, generated_definitions,
    reads::{bounded, decode, null_as_default, require_provider, safe_url},
    repository_page::{defect, next_page, repository, request_page, truncate_characters},
    transport::RequestFailure,
};
use dex_connectors_sdk::{
    Call, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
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
    ) -> Result<(ReleasePage, Receipt), RequestFailure> {
        let (owner, repository) = repository(&input.owner, &input.repository)?;
        let (size, page) = request_page(input.page_size, input.page, 30)?;
        let body_limit = if input.max_body_characters == 0 {
            4000
        } else {
            input.max_body_characters
        };
        if !(1..=16384).contains(&body_limit) {
            return Err(defect());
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
            return Err(RequestFailure::malformed(receipt));
        }
        let releases = rows
            .into_iter()
            .map(|release| release.output(body_limit as usize))
            .collect::<Option<Vec<_>>>()
            .ok_or_else(|| RequestFailure::malformed(receipt.clone()))?;
        let next_page = next_page(response.link_headers(), page)
            .ok_or_else(|| RequestFailure::malformed(receipt.clone()))?;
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
        let (body, body_truncated) = truncate_characters(self.body, body_limit);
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
