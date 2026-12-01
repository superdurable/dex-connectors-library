// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Authenticated GitHub REST reads from Dex Flows.

mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod models;
mod reads;
mod releases;
mod transport;

pub use credentials::Credentials;
pub use models::*;
pub use reads::*;
pub use releases::*;
pub use transport::{Client, Config};
