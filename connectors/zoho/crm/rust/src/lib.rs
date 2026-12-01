// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Zoho CRM record queries for Dex Flows.

mod coql;
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod models;
mod queries;
mod results;
mod transport;

pub use coql::{build_find_records_query, build_list_modified_records_query};
pub use credentials::Credentials;
pub use models::*;
pub use queries::*;
pub use transport::{Client, Config};
