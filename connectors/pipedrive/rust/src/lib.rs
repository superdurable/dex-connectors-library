// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Pipedrive CRM queries for Dex Flows.

mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod queries;
mod records;
mod transport;

pub use credentials::Credentials;
pub use generated_definitions::*;
pub use queries::*;
pub use records::{CRMObject, ObjectPage};
pub use transport::{Client, Config};
