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

fn is_zero(value: &i64) -> bool {
    *value == 0
}
