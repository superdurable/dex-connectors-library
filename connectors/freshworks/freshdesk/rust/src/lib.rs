// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Freshdesk ticket reads and searches in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod client;
mod queries;
mod tickets;

pub use client::{Client, Config, Credentials};
pub use queries::*;
pub use tickets::*;
