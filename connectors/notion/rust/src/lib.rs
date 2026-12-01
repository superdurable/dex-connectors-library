// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Typed Notion operations for Dex Flows.

mod client;
mod content;
mod create_page;
mod data_source;
mod database_query;
mod filter;
#[rustfmt::skip]
mod generated_definitions;
#[rustfmt::skip]
mod generated_trigger_bindings;
mod models;
mod properties;
mod queries;
mod records;
mod row_changes;
mod row_trigger;
mod update_page;

pub use client::{Client, Config, Credentials};
pub use create_page::{
    CreatePageInput, CreatePageOperation, CreatePageOutput, new_create_page_step,
};
pub use database_query::{
    QueryDatabaseInput, QueryDatabaseOperation, QueryDatabaseOutput, new_query_database_step,
};
pub use filter::{QueryFilter, QuerySort};
pub use generated_trigger_bindings::{
    DatabaseRowChangedTrigger, define_database_row_changed_trigger_binding,
};
pub use models::*;
pub use properties::{PropertyValue, TITLE_PROPERTY_ID};
pub use queries::*;
pub use row_changes::{
    DatabaseRowChangeKind, DatabaseRowChangedEvent, DatabaseRowChangedTriggerConfiguration,
};
pub use row_trigger::{
    ProjectDatabaseRowChangedRoute, ProjectDatabaseRowTriggerRunner,
    new_database_row_changed_trigger, new_project_database_row_changed_trigger,
    new_project_database_row_trigger_runner,
};
pub use update_page::{
    UpdatePagePropertiesInput, UpdatePagePropertiesOperation, UpdatePagePropertiesOutput,
    new_update_page_properties_step,
};
