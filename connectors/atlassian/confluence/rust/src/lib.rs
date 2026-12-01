// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Confluence Cloud queries and mutations for Dex Flows.

mod adf;
mod client;
mod comment;
mod create_page;
mod credentials;
mod document;
#[rustfmt::skip]
mod generated_definitions;
mod page;
mod search;
mod storage;
mod update_page;
mod written_body;

pub use client::{Client, Config};
pub use comment::*;
pub use create_page::*;
pub use credentials::Credentials;
pub use page::*;
pub use search::*;
pub use update_page::*;
