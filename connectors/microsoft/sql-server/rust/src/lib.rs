// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Microsoft SQL Server connections for Dex Flows.

mod client;
mod failure;
#[rustfmt::skip]
mod generated_definitions;
mod query;
mod session;
mod statement;
mod values;

pub use client::{Client, Config, Credentials, Encryption};
pub use query::new_query_rows_step as new_query_step;
pub use query::{QueryRowsInput, QueryRowsOperation, RowSet, new_query_rows_step};
pub use values::Column;
