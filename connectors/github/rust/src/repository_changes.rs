// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, CommitPage, CommitSummary, ListCommitsInput, ListMergedPullRequestsInput,
    ListPullRequestFilesInput, MergedPullRequest, MergedPullRequestPage, PullRequestFile,
    PullRequestFilePage, generated_definitions,
    reads::{bounded, decode, null_as_default, require_provider, safe_url},
    repository_page::{
        AccountRecord, LabelRecord, MAXIMUM_LABEL_BYTES, MAXIMUM_LOGIN_BYTES, MAXIMUM_TITLE_BYTES,
        bounded_names, defect, is_query_text, next_page, provider_time, repository, request_page,
        truncate_characters, valid_window,
    },
    transport::{RequestFailure, Response},
};
use dex_connectors_sdk::{
    Call, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    Rfc3339NanoTimestamp, ValidationError,
};
use serde::Deserialize;
use std::sync::Arc;

impl Client {
    /// Bind the Query that searches one page of merged pull requests.
    pub fn list_merged_pull_requests(self: &Arc<Self>) -> ListMergedPullRequestsOperation {
        ListMergedPullRequestsOperation(self.clone())
    }

    /// Bind the Query that reads files changed by a pull request.
    pub fn list_pull_request_files(self: &Arc<Self>) -> ListPullRequestFilesOperation {
        ListPullRequestFilesOperation(self.clone())
    }

    /// Bind the Query that reads one page of commits in a time window.
    pub fn list_commits(self: &Arc<Self>) -> ListCommitsOperation {
        ListCommitsOperation(self.clone())
    }

    fn repository_response(
        &self,
        call: &Call<'_>,
        path: &str,
        query: impl IntoIterator<Item = (&'static str, String)>,
    ) -> Result<Response, RequestFailure> {
        let mut keys = self.resolve(call)?;
        self.get(call, &mut keys, path, query)
    }

    fn accept_public_page(
        &self,
        response: &Response,
        receipt: &Receipt,
    ) -> Result<(), RequestFailure> {
        self.classify(response, receipt.clone())?;
        response.public_scopes(receipt.clone())
    }
}

/// Read one page of merged pull requests, newest created first.
pub struct ListMergedPullRequestsOperation(Arc<Client>);

impl Query for ListMergedPullRequestsOperation {
    type Input = ListMergedPullRequestsInput;
    type Output = MergedPullRequestPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListMergedPullRequests::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.page(call, input) {
            Ok((page, receipt)) => QueryAttempt::branch("listed", page, receipt, None),
            Err(failure) => failure.attempt("listMergedPullRequests"),
        }
    }
}

impl ListMergedPullRequestsOperation {
    fn page(
        &self,
        call: &Call<'_>,
        input: &ListMergedPullRequestsInput,
    ) -> Result<(MergedPullRequestPage, Receipt), RequestFailure> {
        let (owner, name) = repository(&input.owner, &input.repository)?;
        let (size, page) = request_page(input.page_size, input.page, 30)?;
        if !valid_window(&input.merged_after, &input.merged_before)
            || page > 1000
            || (page - 1) * size >= 1000
        {
            return Err(defect());
        }
        let query = format!(
            "repo:{owner}/{name} is:pr is:merged merged:{}..{}",
            provider_time(&input.merged_after),
            provider_time(&input.merged_before)
        );
        let response = self.0.repository_response(
            call,
            "/search/issues",
            [
                ("q", query),
                ("sort", "created".into()),
                ("order", "desc".into()),
                ("per_page", size.to_string()),
                ("page", page.to_string()),
            ],
        )?;
        let receipt = response.receipt();
        self.0.accept_public_page(&response, &receipt)?;
        let search: SearchPage = decode(&response.body, &receipt)?;
        let (Some(total_count), Some(items)) = (search.total_count, search.items) else {
            return Err(RequestFailure::malformed(receipt));
        };
        let pull_requests = items
            .into_iter()
            .map(|item| item.output(self.0.max_pull_request_body_characters))
            .collect::<Option<Vec<_>>>()
            .ok_or_else(|| RequestFailure::malformed(receipt.clone()))?;
        let next_page = next_page(response.link_headers(), page)
            .ok_or_else(|| RequestFailure::malformed(receipt.clone()))?;
        Ok((
            MergedPullRequestPage {
                pull_requests,
                total_count: total_count.max(0),
                incomplete_results: search.incomplete_results,
                next_page,
            },
            receipt,
        ))
    }
}

/// Read one page of files changed by a pull request.
pub struct ListPullRequestFilesOperation(Arc<Client>);

impl Query for ListPullRequestFilesOperation {
    type Input = ListPullRequestFilesInput;
    type Output = PullRequestFilePage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListPullRequestFiles::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.page(call, input) {
            Ok((page, receipt)) => QueryAttempt::branch("listed", page, receipt, None),
            Err(failure) => failure.attempt("listPullRequestFiles"),
        }
    }
}

impl ListPullRequestFilesOperation {
    fn page(
        &self,
        call: &Call<'_>,
        input: &ListPullRequestFilesInput,
    ) -> Result<(PullRequestFilePage, Receipt), RequestFailure> {
        let (owner, name) = repository(&input.owner, &input.repository)?;
        let (size, page) = request_page(input.page_size, input.page, 50)?;
        if input.number <= 0 {
            return Err(defect());
        }
        let path = format!("/repos/{owner}/{name}/pulls/{}/files", input.number);
        let response = self.0.repository_response(
            call,
            &path,
            [("per_page", size.to_string()), ("page", page.to_string())],
        )?;
        let receipt = response.receipt();
        self.0.accept_public_page(&response, &receipt)?;
        let rows: Vec<FileRecord> = decode(&response.body, &receipt)?;
        let files = rows
            .into_iter()
            .map(|row| row.output(self.0.max_patch_characters))
            .collect::<Option<Vec<_>>>()
            .ok_or_else(|| RequestFailure::malformed(receipt.clone()))?;
        let next_page = next_page(response.link_headers(), page)
            .ok_or_else(|| RequestFailure::malformed(receipt.clone()))?;
        Ok((PullRequestFilePage { files, next_page }, receipt))
    }
}

/// Read one page of commits without returning Git author or committer email addresses.
pub struct ListCommitsOperation(Arc<Client>);

impl Query for ListCommitsOperation {
    type Input = ListCommitsInput;
    type Output = CommitPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListCommits::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.page(call, input) {
            Ok((page, receipt)) => QueryAttempt::branch("listed", page, receipt, None),
            Err(failure) => failure.attempt("listCommits"),
        }
    }
}

impl ListCommitsOperation {
    fn page(
        &self,
        call: &Call<'_>,
        input: &ListCommitsInput,
    ) -> Result<(CommitPage, Receipt), RequestFailure> {
        let (owner, name) = repository(&input.owner, &input.repository)?;
        let (size, page) = request_page(input.page_size, input.page, 30)?;
        if !valid_window(&input.since, &input.until)
            || !is_query_text(&input.path, 4096, true)
            || !is_query_text(&input.reference, 255, false)
        {
            return Err(defect());
        }
        let mut query = vec![
            ("since", provider_time(&input.since)),
            ("until", provider_time(&input.until)),
            ("per_page", size.to_string()),
            ("page", page.to_string()),
        ];
        if !input.path.is_empty() {
            query.push(("path", input.path.clone()));
        }
        if !input.reference.is_empty() {
            query.push(("sha", input.reference.clone()));
        }
        let path = format!("/repos/{owner}/{name}/commits");
        let response = self.0.repository_response(call, &path, query)?;
        let mut receipt = response.receipt();
        if response.status == 409 {
            response.public_scopes(receipt.clone())?;
            receipt
                .metadata
                .insert("repositoryEmpty".into(), "true".into());
            return Ok((CommitPage::default(), receipt));
        }

        self.0.accept_public_page(&response, &receipt)?;
        let rows: Vec<CommitRecord> = decode(&response.body, &receipt)?;
        let commits = rows
            .into_iter()
            .map(|row| row.output(self.0.max_commit_message_characters))
            .collect::<Option<Vec<_>>>()
            .ok_or_else(|| RequestFailure::malformed(receipt.clone()))?;
        let next_page = next_page(response.link_headers(), page)
            .ok_or_else(|| RequestFailure::malformed(receipt.clone()))?;
        Ok((CommitPage { commits, next_page }, receipt))
    }
}

/// Build a typed merged pull request Query Step.
pub fn new_list_merged_pull_requests_step<I>(
    config: QueryStepConfig<I, ListMergedPullRequestsOperation>,
) -> Result<QueryStep<I, ListMergedPullRequestsOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

/// Build a typed pull request file Query Step.
pub fn new_list_pull_request_files_step<I>(
    config: QueryStepConfig<I, ListPullRequestFilesOperation>,
) -> Result<QueryStep<I, ListPullRequestFilesOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

/// Build a typed commit page Query Step.
pub fn new_list_commits_step<I>(
    config: QueryStepConfig<I, ListCommitsOperation>,
) -> Result<QueryStep<I, ListCommitsOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct SearchPage {
    total_count: Option<i64>,
    #[serde(deserialize_with = "null_as_default")]
    incomplete_results: bool,
    items: Option<Vec<SearchItem>>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct SearchItem {
    #[serde(deserialize_with = "null_as_default")]
    number: i64,
    #[serde(deserialize_with = "null_as_default")]
    title: String,
    #[serde(deserialize_with = "null_as_default")]
    body: String,
    #[serde(deserialize_with = "null_as_default")]
    html_url: String,
    user: Option<AccountRecord>,
    #[serde(deserialize_with = "null_as_default")]
    labels: Vec<LabelRecord>,
    pull_request: Option<SearchPullRequest>,
}

#[derive(Deserialize)]
struct SearchPullRequest {
    merged_at: Option<Rfc3339NanoTimestamp>,
}

impl SearchItem {
    fn output(self, body_limit: usize) -> Option<MergedPullRequest> {
        let merged_at = self.pull_request?.merged_at?.to_utc();
        if self.number <= 0 {
            return None;
        }
        let (body, body_truncated) = truncate_characters(self.body, body_limit);
        Some(MergedPullRequest {
            number: self.number,
            title: bounded(&self.title, MAXIMUM_TITLE_BYTES),
            body,
            body_truncated,
            url: safe_url(&self.html_url),
            author_login: self.user.map_or_else(String::new, |user| {
                bounded(&user.login, MAXIMUM_LOGIN_BYTES)
            }),
            merged_at,
            labels: bounded_names(
                self.labels.into_iter().map(|label| label.name),
                MAXIMUM_LABEL_BYTES,
            ),
        })
    }
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct FileRecord {
    #[serde(deserialize_with = "null_as_default")]
    filename: String,
    #[serde(deserialize_with = "null_as_default")]
    previous_filename: String,
    #[serde(deserialize_with = "null_as_default")]
    status: String,
    #[serde(deserialize_with = "null_as_default")]
    additions: i64,
    #[serde(deserialize_with = "null_as_default")]
    deletions: i64,
    #[serde(deserialize_with = "null_as_default")]
    changes: i64,
    #[serde(deserialize_with = "null_as_default")]
    patch: String,
}

impl FileRecord {
    fn output(self, patch_limit: usize) -> Option<PullRequestFile> {
        let status = bounded(&self.status, 32);
        if !is_filename(&self.filename)
            || status.is_empty()
            || (!self.previous_filename.is_empty() && !is_filename(&self.previous_filename))
        {
            return None;
        }
        let (patch, patch_truncated) = truncate_characters(self.patch, patch_limit);
        Some(PullRequestFile {
            filename: self.filename,
            previous_filename: self.previous_filename,
            status,
            additions: self.additions.max(0),
            deletions: self.deletions.max(0),
            changes: self.changes.max(0),
            patch,
            patch_truncated,
        })
    }
}

fn is_filename(value: &str) -> bool {
    !value.is_empty() && value.len() <= 4096 && !value.contains('\0')
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct CommitRecord {
    #[serde(deserialize_with = "null_as_default")]
    sha: String,
    #[serde(deserialize_with = "null_as_default")]
    html_url: String,
    author: Option<AccountRecord>,
    #[serde(deserialize_with = "null_as_default")]
    commit: CommitRecordDetails,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct CommitRecordDetails {
    #[serde(deserialize_with = "null_as_default")]
    message: String,
    author: Option<CommitActor>,
    committer: Option<CommitActor>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct CommitActor {
    #[serde(deserialize_with = "null_as_default")]
    name: String,
    date: Option<Rfc3339NanoTimestamp>,
}

impl CommitRecord {
    fn output(self, message_limit: usize) -> Option<CommitSummary> {
        if !matches!(self.sha.len(), 40 | 64)
            || !self
                .sha
                .bytes()
                .all(|byte| byte.is_ascii_digit() || (b'a'..=b'f').contains(&byte))
        {
            return None;
        }
        let author = self.commit.author?;
        let (message, message_truncated) = truncate_characters(self.commit.message, message_limit);
        Some(CommitSummary {
            sha: self.sha,
            message,
            message_truncated,
            author_login: self.author.map_or_else(String::new, |user| {
                bounded(&user.login, MAXIMUM_LOGIN_BYTES)
            }),
            author_name: bounded(&author.name, 256),
            authored_at: author.date?.to_utc(),
            committed_at: self.commit.committer?.date?.to_utc(),
            url: safe_url(&self.html_url),
        })
    }
}
