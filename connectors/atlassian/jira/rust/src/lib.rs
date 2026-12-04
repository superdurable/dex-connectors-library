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
#[rustfmt::skip]
mod generated_trigger_bindings;
mod issue;
mod issue_change_cursor;
mod issue_changes;
mod issue_trigger;
mod jql;
mod queries;
mod transition_issue;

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

pub use generated_trigger_bindings::{IssueChangedTrigger, define_issue_changed_trigger_binding};
pub use issue_changes::{IssueChangeKind, IssueChangedEvent, IssueChangedTriggerConfiguration};
pub use issue_trigger::{
    ProjectIssueChangedRoute, ProjectIssueChangedTriggerRunner, new_issue_changed_trigger,
    new_project_issue_changed_trigger, new_project_issue_changed_trigger_runner,
};
pub use transition_issue::{
    TransitionIssueInput, TransitionIssueOperation, TransitionIssueOutput, TransitionReference,
    new_transition_issue_step,
};
