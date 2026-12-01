// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Confluence Cloud queries for Dex Flows.

mod adf;
mod client;
mod comment;
mod credentials;
mod document;
#[rustfmt::skip]
mod generated_definitions;
mod page;
mod search;
mod storage;
mod written_body;

pub use client::{Client, Config};
pub use comment::*;
pub use credentials::Credentials;
pub use page::*;
pub use search::*;
