// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Confluence Cloud operations and Triggers for Dex Flows.

mod adf;
mod client;
mod comment;
mod create_page;
mod credentials;
mod document;
#[rustfmt::skip]
mod generated_definitions;
#[rustfmt::skip]
mod generated_trigger_bindings;
mod page;
mod page_changes;
mod page_trigger;
mod search;
mod storage;
mod update_page;
mod written_body;

pub use client::{Client, Config};
pub use comment::*;
pub use create_page::*;
pub use credentials::Credentials;
pub use generated_trigger_bindings::*;
pub use page::*;
pub use page_changes::{PageChangeKind, PageChangedEvent, PageChangedTriggerConfiguration};
pub use page_trigger::{
    ProjectPageChangedRoute, ProjectPageChangedTriggerRunner, new_page_changed_trigger,
    new_project_page_changed_trigger, new_project_page_changed_trigger_runner,
};
pub use search::*;
pub use update_page::*;
