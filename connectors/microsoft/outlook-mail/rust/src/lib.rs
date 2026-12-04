// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Microsoft Graph Outlook Mail operations for Dex Flows.

mod credentials;
mod delivery;
#[rustfmt::skip]
mod generated_definitions;
mod models;
mod queries;
mod requests;
mod results;
mod transport;
mod updates;

pub use credentials::Credentials;
pub use delivery::*;
pub use models::*;
pub use queries::*;
pub use transport::{Client, Config};
pub use updates::*;
