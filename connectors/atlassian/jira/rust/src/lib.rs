// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Search and read Jira Cloud issues from Dex Flows.

mod adf;
mod client;
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod issue;
mod jql;
mod queries;

pub use client::{Client, Config};
pub use credentials::Credentials;
pub use issue::{
    AccountReference, Issue, IssueStatus, IssueTypeReference, PriorityReference, ProjectReference,
};
pub use jql::{IssueSearchFilter, quote_jql_string};
pub use queries::{
    GetIssueInput, GetIssueOperation, SearchIssuesInput, SearchIssuesOperation, SearchIssuesOutput,
    new_get_issue_step, new_search_issues_step,
};
