// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Confluence Cloud queries for Dex Flows.

mod client;
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod search;

pub use client::{Client, Config};
pub use credentials::Credentials;
pub use search::*;
