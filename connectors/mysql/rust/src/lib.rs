// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Bounded MySQL and MariaDB reads from Dex Flows.

mod client;
mod failure;
#[rustfmt::skip]
mod generated_definitions;
mod query;
mod session;
mod statement;
mod values;

pub use client::{Client, Config, Credentials, SslMode};
pub use query::{QueryRowsInput, QueryRowsOperation, RowSet, new_query_rows_step};
pub use values::Column;
