// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Microsoft To Do lists, tasks, and linked resources in Dex Flows.

mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod graph;
mod models;
mod queries;

pub use credentials::Credentials;
pub use graph::{Client, Config};
pub use models::*;
pub use queries::*;
