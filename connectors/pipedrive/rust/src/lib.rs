// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Pipedrive CRM queries and writes for Dex Flows.

mod create;
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod queries;
mod records;
mod transport;
mod upsert;
mod writes;

pub use create::*;
pub use credentials::Credentials;
pub use generated_definitions::*;
pub use queries::*;
pub use records::{CRMObject, ObjectPage};
pub use transport::{Client, Config};
pub use upsert::*;
pub use writes::*;
