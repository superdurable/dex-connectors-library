// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Freshdesk ticket queries and writes in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod client;
mod create;
mod dispatch;
mod note;
mod queries;
mod tickets;
mod update;

pub use client::{Client, Config, Credentials};
pub use create::*;
pub use note::*;
pub use queries::*;
pub use tickets::*;
pub use update::*;
