// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::Rfc3339NanoTimestamp;
use serde::{Deserialize, Serialize};

/// Read the account bound to the chosen GitHub connection.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default)]
pub struct GetAuthenticatedProfileInput {}

/// The authorized GitHub account and its primary verified email.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default)]
pub struct AuthenticatedProfile {
    /// Stable GitHub account ID represented as a decimal string.
    #[serde(rename = "subject")]
    pub subject: String,
    /// GitHub account login.
    #[serde(rename = "login")]
    pub login: String,
    /// Public display name, when supplied.
    #[serde(rename = "name", skip_serializing_if = "String::is_empty")]
    pub name: String,
    /// Primary email address verified by GitHub.
    #[serde(rename = "verifiedEmail")]
    pub verified_email: String,
    /// HTTP or HTTPS avatar URL, when available.
    #[serde(rename = "avatarUrl", skip_serializing_if = "String::is_empty")]
    pub avatar_url: String,
    /// HTTP or HTTPS account page, when available.
    #[serde(rename = "profileUrl", skip_serializing_if = "String::is_empty")]
    pub profile_url: String,
    /// Public company name, when supplied.
    #[serde(rename = "company", skip_serializing_if = "String::is_empty")]
    pub company: String,
    /// HTTP or HTTPS blog URL, when available.
    #[serde(rename = "blogUrl", skip_serializing_if = "String::is_empty")]
    pub blog_url: String,
    /// Public location, when supplied.
    #[serde(rename = "location", skip_serializing_if = "String::is_empty")]
    pub location: String,
    /// Public biography, when supplied.
    #[serde(rename = "bio", skip_serializing_if = "String::is_empty")]
    pub bio: String,
    /// Public Twitter username, when supplied.
    #[serde(rename = "twitterUsername", skip_serializing_if = "String::is_empty")]
    pub twitter_username: String,
    /// Number of public repositories.
    #[serde(rename = "publicRepos")]
    pub public_repos: i64,
    /// Number of followers.
    #[serde(rename = "followers")]
    pub followers: i64,
    /// Number of accounts followed.
    #[serde(rename = "following")]
    pub following: i64,
    /// Account creation time in UTC, when available.
    #[serde(rename = "createdAt", skip_serializing_if = "Option::is_none")]
    pub created_at: Option<Rfc3339NanoTimestamp>,
    /// Account update time in UTC, when available.
    #[serde(rename = "updatedAt", skip_serializing_if = "Option::is_none")]
    pub updated_at: Option<Rfc3339NanoTimestamp>,
}

/// Select public repositories owned by a GitHub account.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default)]
pub struct ListPublicRepositoriesInput {
    /// GitHub account login that owns the repositories.
    #[serde(rename = "login")]
    pub login: String,
    /// Maximum results. Zero uses the connection's default repository limit.
    #[serde(rename = "limit", skip_serializing_if = "is_zero")]
    pub limit: i64,
}

/// A bounded collection of public repositories owned by one GitHub account.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default)]
pub struct PublicRepositories {
    /// Repositories ordered by most recent push, then ascending ID.
    #[serde(rename = "repositories")]
    pub repositories: Vec<Repository>,
    /// Whether the result limit may have excluded additional repositories.
    #[serde(rename = "truncated")]
    pub truncated: bool,
}

/// Public metadata for one GitHub repository.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default)]
pub struct Repository {
    /// Stable GitHub repository ID.
    #[serde(rename = "id")]
    pub id: i64,
    /// Repository name without its owner.
    #[serde(rename = "name")]
    pub name: String,
    /// Repository name qualified by its GitHub owner.
    #[serde(rename = "fullName")]
    pub full_name: String,
    /// Public repository description, when supplied.
    #[serde(rename = "description", skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// HTTP or HTTPS repository page, when available.
    #[serde(rename = "profileUrl", skip_serializing_if = "String::is_empty")]
    pub profile_url: String,
    /// HTTP or HTTPS external project page, when available.
    #[serde(rename = "homepageUrl", skip_serializing_if = "String::is_empty")]
    pub homepage_url: String,
    /// Primary language reported by GitHub, when available.
    #[serde(rename = "language", skip_serializing_if = "String::is_empty")]
    pub language: String,
    /// Bounded topic names reported by GitHub.
    #[serde(rename = "topics", skip_serializing_if = "Vec::is_empty")]
    pub topics: Vec<String>,
    /// Whether the repository is a fork.
    #[serde(rename = "fork")]
    pub fork: bool,
    /// Whether the repository is archived.
    #[serde(rename = "archived")]
    pub archived: bool,
    /// Whether GitHub has disabled the repository.
    #[serde(rename = "disabled")]
    pub disabled: bool,
    /// Number of stars.
    #[serde(rename = "stargazersCount")]
    pub stargazers_count: i64,
    /// Number of forks.
    #[serde(rename = "forksCount")]
    pub forks_count: i64,
    /// Open issue count reported by GitHub.
    #[serde(rename = "openIssuesCount")]
    pub open_issues_count: i64,
    /// Repository creation time in UTC, when available.
    #[serde(rename = "createdAt", skip_serializing_if = "Option::is_none")]
    pub created_at: Option<Rfc3339NanoTimestamp>,
    /// Repository update time in UTC, when available.
    #[serde(rename = "updatedAt", skip_serializing_if = "Option::is_none")]
    pub updated_at: Option<Rfc3339NanoTimestamp>,
    /// Last push time in UTC, when available.
    #[serde(rename = "pushedAt", skip_serializing_if = "Option::is_none")]
    pub pushed_at: Option<Rfc3339NanoTimestamp>,
}

/// ListMergedPullRequestsInput selects one page of pull requests merged within an inclusive time window.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListMergedPullRequestsInput {
    /// Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    pub owner: String,
    /// Repository is the repository name without its owner, such as hello-world.
    pub repository: String,
    /// MergedAfter is the inclusive window start. GitHub search receives it in UTC with second precision.
    pub merged_after: Rfc3339NanoTimestamp,
    /// MergedBefore is the inclusive window end and must be after MergedAfter. GitHub search receives it in
    /// UTC with second precision.
    pub merged_before: Rfc3339NanoTimestamp,
    /// `page_size` is 1 through 100. Zero selects 30.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Page is one-based. Zero selects 1.
    #[serde(skip_serializing_if = "is_zero")]
    pub page: i64,
}

/// MergedPullRequestPage is one bounded GitHub search page. NextPage is zero when no page follows.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MergedPullRequestPage {
    /// PullRequests holds this page's merged pull requests, newest created first.
    pub pull_requests: Vec<MergedPullRequest>,
    /// TotalCount is GitHub's count of every matching pull request. It can exceed the 1000 results that
    /// GitHub search serves. Narrow the window to read them all.
    pub total_count: i64,
    /// IncompleteResults reports that GitHub search timed out before it found every match.
    pub incomplete_results: bool,
    /// `next_page` is the one-based page that follows, or zero when this is the last page.
    pub next_page: i64,
}

/// MergedPullRequest is one merged pull request with bounded text.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct MergedPullRequest {
    /// Number is the pull request number within its repository.
    pub number: i64,
    /// Title is the trimmed pull request title, bounded to 1024 bytes.
    pub title: String,
    /// Body is the beginning of the pull request body, bounded by the maxPullRequestBodyCharacters
    /// configuration field.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub body: String,
    /// BodyTruncated reports that Body omits the end of the pull request body.
    pub body_truncated: bool,
    /// URL is the pull request's GitHub web URL, or empty when GitHub returns an unsafe URL.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// AuthorLogin is the author's GitHub login, or empty when GitHub omits the author.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub author_login: String,
    /// MergedAt is the merge time in UTC.
    pub merged_at: Rfc3339NanoTimestamp,
    /// Labels holds up to 100 non-empty label names, each bounded to 256 bytes.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub labels: Vec<String>,
}

/// ListPullRequestFilesInput selects one page of files changed by one pull request.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListPullRequestFilesInput {
    /// Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    pub owner: String,
    /// Repository is the repository name without its owner, such as hello-world.
    pub repository: String,
    /// Number is the positive pull request number.
    pub number: i64,
    /// `page_size` is 1 through 100. Zero selects 50.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Page is one-based. Zero selects 1.
    #[serde(skip_serializing_if = "is_zero")]
    pub page: i64,
}

/// PullRequestFilePage is one bounded page of changed files. NextPage is zero when no page follows.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PullRequestFilePage {
    /// Files holds this page's changed files in GitHub's order.
    pub files: Vec<PullRequestFile>,
    /// `next_page` is the one-based page that follows, or zero when this is the last page.
    pub next_page: i64,
}

/// PullRequestFile is one file changed by a pull request, with a bounded patch.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PullRequestFile {
    /// Filename is the file's repository path after the change.
    pub filename: String,
    /// PreviousFilename is the file's path before a rename, or empty.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub previous_filename: String,
    /// Status is GitHub's change status, such as added, modified, removed, or renamed.
    pub status: String,
    /// Additions is the number of added lines.
    pub additions: i64,
    /// Deletions is the number of removed lines.
    pub deletions: i64,
    /// Changes is the number of changed lines.
    pub changes: i64,
    /// Patch is the beginning of the file's unified diff, bounded by the maxPatchCharacters configuration
    /// field. GitHub omits the patch for a binary or very large file, which leaves Patch empty.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub patch: String,
    /// PatchTruncated reports that Patch omits the end of GitHub's patch.
    pub patch_truncated: bool,
}

/// ListCommitsInput selects one page of commits within a time window, optionally from one ref and path.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListCommitsInput {
    /// Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    pub owner: String,
    /// Repository is the repository name without its owner, such as hello-world.
    pub repository: String,
    /// Since is the window start. GitHub receives it as since, in UTC with second precision.
    pub since: Rfc3339NanoTimestamp,
    /// Until is the window end and must be after Since. GitHub receives it as until, in UTC with second
    /// precision.
    pub until: Rfc3339NanoTimestamp,
    /// Path limits commits to those that changed one file or directory path.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub path: String,
    /// Ref is a branch, tag, or commit SHA. Empty selects the repository default branch.
    #[serde(rename = "ref", skip_serializing_if = "String::is_empty")]
    pub reference: String,
    /// `page_size` is 1 through 100. Zero selects 30.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Page is one-based. Zero selects 1.
    #[serde(skip_serializing_if = "is_zero")]
    pub page: i64,
}

/// CommitPage is one bounded page of commits. NextPage is zero when no page follows.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CommitPage {
    /// Commits holds this page's commits in GitHub's order, newest first.
    pub commits: Vec<CommitSummary>,
    /// `next_page` is the one-based page that follows, or zero when this is the last page.
    pub next_page: i64,
}

/// CommitSummary is one commit with a bounded message. It never contains commit email addresses.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CommitSummary {
    /// SHA is the commit's lowercase hexadecimal SHA-1 or SHA-256 object name.
    pub sha: String,
    /// Message is the beginning of the commit message, bounded by the maxCommitMessageCharacters
    /// configuration field.
    pub message: String,
    /// MessageTruncated reports that Message omits the end of the commit message.
    pub message_truncated: bool,
    /// AuthorLogin is the GitHub login linked to the commit author, or empty when GitHub links none.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub author_login: String,
    /// AuthorName is the trimmed Git author name, bounded to 256 bytes.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub author_name: String,
    /// AuthoredAt is the Git author time in UTC.
    pub authored_at: Rfc3339NanoTimestamp,
    /// CommittedAt is the Git committer time in UTC.
    pub committed_at: Rfc3339NanoTimestamp,
    /// URL is the commit's GitHub web URL, or empty when GitHub returns an unsafe URL.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
}

/// ListIssuesInput selects one page of a repository's issues, newest created first.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListIssuesInput {
    /// Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored.
    pub owner: String,
    /// Repository is the repository name without its owner, such as hello-world.
    pub repository: String,
    /// State is open, closed, or all. Empty selects open.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub state: String,
    /// Labels keeps only issues that carry every listed label name. A name cannot contain a comma, because
    /// GitHub receives the list comma-separated.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub labels: Vec<String>,
    /// Creator keeps only issues opened by this GitHub login.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub creator: String,
    /// UpdatedSince keeps only issues updated at or after this time. GitHub receives it in UTC with second
    /// precision.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub updated_since: Option<Rfc3339NanoTimestamp>,
    /// `page_size` is 1 through 100. Zero selects 30.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Page is one-based. Zero selects 1.
    #[serde(skip_serializing_if = "is_zero")]
    pub page: i64,
    /// MaxBodyCharacters bounds each issue body to 1 through 16384 Unicode characters. Zero selects 4000.
    #[serde(skip_serializing_if = "is_zero")]
    pub max_body_characters: i64,
}

/// IssuePage is one bounded page of issues. NextPage is zero when no page follows.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct IssuePage {
    /// Issues holds this page's issues, newest created first. GitHub also lists pull requests, which are
    /// left out, so a page can hold fewer than `page_size` issues while `next_page` is nonzero.
    pub issues: Vec<Issue>,
    /// `next_page` is the one-based page that follows, or zero when this is the last page.
    pub next_page: i64,
}

/// Issue is one repository issue with a bounded body.
#[derive(Clone, Debug, Default, Deserialize, PartialEq, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct Issue {
    /// Number is the issue number within its repository.
    pub number: i64,
    /// NodeID is GitHub's global node ID for the issue, such as I_kwDOAbCdEs4AAAAM.
    pub node_id: String,
    /// Title is the trimmed issue title, bounded to 1024 bytes.
    pub title: String,
    /// Body is the beginning of the Markdown body, bounded by ListIssuesInput.MaxBodyCharacters. It keeps the
    /// hidden marker comment of an issue that createIssue wrote.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub body: String,
    /// BodyTruncated reports that Body omits the end of the issue body.
    pub body_truncated: bool,
    /// State is open or closed.
    pub state: String,
    /// StateReason is GitHub's reason for the state, such as completed, not_planned, or reopened, when set.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub state_reason: String,
    /// URL is the issue's GitHub web URL, or empty when GitHub returns an unsafe URL.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub url: String,
    /// AuthorLogin is the login of the account that opened the issue, or empty when GitHub omits it.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub author_login: String,
    /// Labels holds up to 100 label names, each bounded to 256 bytes.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub labels: Vec<String>,
    /// Assignees holds up to 100 assignee logins.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub assignees: Vec<String>,
    /// Comments is the number of comments on the issue.
    pub comments: i64,
    /// CreatedAt is the creation time in UTC.
    pub created_at: Rfc3339NanoTimestamp,
    /// UpdatedAt is the last update time in UTC.
    pub updated_at: Rfc3339NanoTimestamp,
    /// ClosedAt is the close time in UTC, absent for an open issue.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub closed_at: Option<Rfc3339NanoTimestamp>,
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}
