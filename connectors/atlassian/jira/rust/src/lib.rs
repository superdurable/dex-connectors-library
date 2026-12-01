// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Work with Jira Cloud issues and comments from Dex Flows.

mod add_comment;
mod adf;
mod client;
mod create_issue;
mod credentials;
mod fenced_write;
#[rustfmt::skip]
mod generated_definitions;
mod issue;
mod jql;
mod queries;

pub use add_comment::{
    AddCommentInput, AddCommentOperation, AddCommentOutput, new_add_comment_step,
};
pub use client::{Client, Config};
pub use create_issue::{
    CreateIssueInput, CreateIssueOperation, CreateIssueOutput, new_create_issue_step,
};
pub use credentials::Credentials;
pub use issue::{
    AccountReference, Issue, IssueStatus, IssueTypeReference, PriorityReference, ProjectReference,
};
pub use jql::{IssueSearchFilter, quote_jql_string};
pub use queries::{
    GetIssueInput, GetIssueOperation, SearchIssuesInput, SearchIssuesOperation, SearchIssuesOutput,
    new_get_issue_step, new_search_issues_step,
};
