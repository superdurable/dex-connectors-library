// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Google Calendar event and availability operations for Dex Flows.

mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod models;
mod mutations;
mod queries;
mod responses;
mod transport;

pub use credentials::Credentials;
pub use models::*;
pub use mutations::*;
pub use queries::*;
pub use transport::{Client, Config};
