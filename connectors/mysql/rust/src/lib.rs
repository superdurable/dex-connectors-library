// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Bounded MySQL and MariaDB reads and transactional writes from Dex Flows.

mod client;
mod execute;
mod failure;
#[rustfmt::skip]
mod generated_definitions;
mod query;
mod session;
mod statement;
mod values;

pub use client::{Client, Config, Credentials, SslMode};
pub use execute::{
    ExecuteStatementInput, ExecuteStatementNonIdempotentOperation, ExecuteStatementOperation,
    StatementExecution, new_execute_statement_non_idempotent_step, new_execute_statement_step,
};
pub use query::{QueryRowsInput, QueryRowsOperation, RowSet, new_query_rows_step};
pub use values::Column;
