// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Authenticated GitHub REST operations from Dex Flows.

mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod issue_creation;
mod issue_dispatch;
mod issue_updates;
mod issues;
mod models;
mod reads;
mod releases;
mod repository_changes;
mod repository_page;
mod transport;

pub use credentials::Credentials;
pub use issue_creation::*;
pub use issue_updates::*;
pub use issues::*;
pub use models::*;
pub use reads::*;
pub use releases::*;
pub use repository_changes::*;
pub use transport::{Client, Config};
