// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Config, Encryption, ExecuteStatementInput, RowSet, StatementExecution,
    failure::DatabaseFailure, statement::BoundStatement, values,
};
use dex_connectors_sdk::FailureKind;
use mssql_tds::{
    connection::{
        client_context::{ClientContext, TdsAuthenticationMethod},
        tds_client::{ResultSet, StatementResult, TdsClient},
    },
    connection_provider::tds_connection_provider::TdsConnectionProvider,
    core::EncryptionSetting,
    datatypes::column_values::ColumnValues,
    message::transaction_management::TransactionIsolationLevel,
};
use std::time::{Duration, Instant};

const SETTINGS: &str = "SET LANGUAGE us_english; SET DATEFORMAT ymd; SET XACT_ABORT ON; SET NOCOUNT OFF; \
    SET IMPLICIT_TRANSACTIONS OFF; SET ANSI_NULLS ON; SET ANSI_PADDING ON; SET ANSI_WARNINGS ON; \
    SET ARITHABORT ON; SET CONCAT_NULL_YIELDS_NULL ON; SET QUOTED_IDENTIFIER ON; \
    SET NUMERIC_ROUNDABORT OFF; SET TRANSACTION ISOLATION LEVEL READ COMMITTED; ";

pub(crate) struct Session {
    client: TdsClient,
    process_id: Option<u32>,
    server_version: Option<String>,
}

pub(crate) enum CommitFailure {
    RolledBack(DatabaseFailure),
    Unknown(DatabaseFailure),
}

pub(crate) fn on_database_thread<T: Send>(
    run: impl FnOnce(tokio::runtime::Runtime) -> T + Send,
) -> Result<T, DatabaseFailure> {
    // Dex calls synchronous operations from Worker threads that may already run Tokio.
    std::thread::scope(|scope| {
        let unavailable = |_| {
            DatabaseFailure::retry(
                FailureKind::Availability,
                "SQL Server database executor is unavailable",
            )
        };
        let worker = std::thread::Builder::new()
            .name("sql-server-operation".into())
            .spawn_scoped(scope, move || {
                let executor = tokio::runtime::Builder::new_current_thread()
                    .enable_all()
                    .build()
                    .map_err(unavailable)?;
                Ok(run(executor))
            })
            .map_err(unavailable)?;
        worker
            .join()
            .unwrap_or_else(|panic| std::panic::resume_unwind(panic))
    })
}

pub(crate) fn call_budget(config: &Config) -> Duration {
    config.connect_timeout + config.statement_timeout + Duration::from_secs(5)
}

impl Session {
    pub(crate) async fn connect(config: &Config, password: &str) -> Result<Self, DatabaseFailure> {
        let mut context = ClientContext::default();
        context.user_name = config.user.clone();
        context.password = password.into();
        context.database = config.database.clone();
        context.application_name = "dex-sql-server-connector".into();
        context.tds_authentication_method = TdsAuthenticationMethod::Password;
        context.connect_retry_count = 0;
        context.connect_timeout = seconds(config.connect_timeout);
        context.login_timeout = Some(context.connect_timeout);
        context.encryption_options.mode = match config.encrypt {
            Encryption::Mandatory | Encryption::TrustServerCertificate => {
                EncryptionSetting::Required
            }
            Encryption::Strict => EncryptionSetting::Strict,
            Encryption::Disable => EncryptionSetting::PreferOff,
        };
        context.encryption_options.trust_server_certificate =
            matches!(config.encrypt, Encryption::TrustServerCertificate);
        let host = if config.encrypt == Encryption::Disable && config.host == "localhost" {
            "127.0.0.1"
        } else {
            &config.host
        };
        let target = format!("tcp:{host},{}", config.port);
        let provider = TdsConnectionProvider::new();
        let client = tokio::time::timeout(
            config.connect_timeout,
            provider.create_client(context, &target, None),
        )
        .await
        .map_err(|_| {
            DatabaseFailure::retry(
                FailureKind::Availability,
                "SQL Server did not connect in time",
            )
        })?
        .map_err(|error| DatabaseFailure::from_driver(&error, true))?;
        Ok(Self {
            client,
            process_id: None,
            server_version: None,
        })
    }

    pub(crate) async fn read(
        &mut self,
        config: &Config,
        statement: BoundStatement,
    ) -> Result<RowSet, DatabaseFailure> {
        self.begin(config).await?;
        tokio::time::timeout(config.statement_timeout, async {
            self.execute(statement).await?;
            self.read_rows(config, "SQL Server query requires one result set")
                .await
        })
        .await
        .map_err(|_| DatabaseFailure::statement_timeout())?
    }

    pub(crate) async fn write(
        &mut self,
        config: &Config,
        statement: BoundStatement,
        input: &ExecuteStatementInput,
    ) -> Result<StatementExecution, DatabaseFailure> {
        self.begin(config).await?;
        tokio::time::timeout(config.statement_timeout, async {
            let first_result = self.execute(statement).await?;
            let output = if input.returns_output_rows {
                let result = self.read_rows(config, "SQL Server returnsOutputRows requires an OUTPUT result set").await?;
                if result.truncated {
                    return Err(DatabaseFailure::new(Some("limitExceeded"), FailureKind::ResponseTooLarge,
                        "SQL Server OUTPUT exceeded maxRows or maxResponseBytes and the transaction rolled back"));
                }
                StatementExecution {
                    rows_affected: result.rows.len() as i64,
                    columns: result.columns,
                    rows: result.rows,
                }
            } else {
                StatementExecution { rows_affected: self.sum_affected_rows(first_result).await?, ..StatementExecution::default() }
            };
            if input.max_rows_affected.is_some_and(|limit| output.rows_affected > limit) {
                return Err(DatabaseFailure::new(Some("limitExceeded"), FailureKind::Conflict,
                    "SQL Server affected more rows than maxRowsAffected and the transaction rolled back"));
            }
            Ok(output)
        }).await.map_err(|_| DatabaseFailure::statement_timeout())?
    }

    pub(crate) async fn commit(&mut self, deadline: Instant) -> Result<(), CommitFailure> {
        if self.client.command_is_busy() {
            return Err(CommitFailure::RolledBack(DatabaseFailure::protocol()));
        }
        if Instant::now() >= deadline {
            return Err(CommitFailure::RolledBack(DatabaseFailure::retry(
                FailureKind::Availability,
                "SQL Server rolled back before sending COMMIT",
            )));
        }
        match tokio::time::timeout_at(deadline.into(), self.client.commit_transaction(None, None))
            .await
        {
            Ok(Ok(())) => Ok(()),
            Ok(Err(error)) => {
                let failure = DatabaseFailure::from_driver(&error, false);
                if failure
                    .diagnostic
                    .is_some_and(|(number, _, _)| matches!(number, 1205 | 3902 | 3903))
                {
                    Err(CommitFailure::RolledBack(failure))
                } else {
                    Err(CommitFailure::Unknown(commit_unknown(failure.diagnostic)))
                }
            }
            Err(_) => Err(CommitFailure::Unknown(commit_unknown(None))),
        }
    }

    pub(crate) fn receipt_metadata(&self) -> impl Iterator<Item = (String, String)> {
        let process = self
            .process_id
            .map(|id| ("processId".into(), id.to_string()));
        let version = self
            .server_version
            .as_ref()
            .map(|version| ("serverVersion".into(), version.clone()));
        process.into_iter().chain(version)
    }

    async fn begin(&mut self, config: &Config) -> Result<(), DatabaseFailure> {
        self.configure(config).await?;
        self.client
            .begin_transaction(TransactionIsolationLevel::ReadCommitted, None)
            .await
            .map_err(statement_failure)
    }

    async fn execute(
        &mut self,
        statement: BoundStatement,
    ) -> Result<StatementResult, DatabaseFailure> {
        self.client
            .execute_sp_executesql(statement.sql, statement.parameters, ())
            .await
            .map_err(statement_failure)
    }

    async fn sum_affected_rows(
        &mut self,
        mut result: StatementResult,
    ) -> Result<i64, DatabaseFailure> {
        let mut total = 0u64;
        loop {
            let count = match result {
                StatementResult::End => break,
                StatementResult::NoRows { rows_affected } => rows_affected,
                StatementResult::Rows => {
                    // Discard rows without decoding their column payloads.
                    while self
                        .client
                        .next_row_cursor()
                        .await
                        .map_err(statement_failure)?
                    {}
                    self.client.last_result_row_count()
                }
            };
            total = total
                .checked_add(count.unwrap_or(0))
                .ok_or_else(DatabaseFailure::protocol)?;
            result = self.client.advance().await.map_err(statement_failure)?;
        }
        i64::try_from(total).map_err(|_| DatabaseFailure::protocol())
    }

    async fn configure(&mut self, config: &Config) -> Result<(), DatabaseFailure> {
        // A capped UTF-16 value still exceeds the JSON budget after conversion.
        let text_limit = config.max_response_bytes * 2 + 2;
        let sql = format!(
            "{SETTINGS}SET TEXTSIZE {text_limit}; SET LOCK_TIMEOUT {}; SELECT @@SPID, CAST(SERVERPROPERTY('ProductVersion') AS nvarchar(128))",
            config.statement_timeout.as_nanos().div_ceil(1_000_000)
        );
        self.client
            .execute(sql, ())
            .await
            .map_err(statement_failure)?;
        if !self.client.on_rows()
            && !self
                .client
                .advance_to_rows()
                .await
                .map_err(statement_failure)?
        {
            return Err(DatabaseFailure::protocol());
        }
        let identity = self.client.next_row().await.map_err(statement_failure)?;
        let identity = identity.as_deref().ok_or_else(DatabaseFailure::protocol)?;
        let (process, version) = match identity {
            [
                ColumnValues::SmallInt(process),
                ColumnValues::String(version),
            ] => (u32::try_from(*process).ok(), version.to_utf8_string()),
            [ColumnValues::Int(process), ColumnValues::String(version)] => {
                (u32::try_from(*process).ok(), version.to_utf8_string())
            }
            _ => return Err(DatabaseFailure::protocol()),
        };
        self.process_id = process;
        if !version.is_empty()
            && version.len() <= 128
            && version.bytes().all(|byte| (32..=126).contains(&byte))
        {
            self.server_version = Some(version);
        }
        if self
            .client
            .next_row()
            .await
            .map_err(statement_failure)?
            .is_some()
            || self
                .client
                .advance_to_rows()
                .await
                .map_err(statement_failure)?
        {
            return Err(DatabaseFailure::protocol());
        }
        Ok(())
    }

    async fn read_rows(
        &mut self,
        config: &Config,
        missing_result: &str,
    ) -> Result<RowSet, DatabaseFailure> {
        if !self.client.on_rows()
            && !self
                .client
                .advance_to_rows()
                .await
                .map_err(statement_failure)?
        {
            return Err(DatabaseFailure::defect(
                FailureKind::Validation,
                missing_result,
            ));
        }
        let mut output = RowSet {
            columns: values::columns(self.client.get_metadata())?,
            ..RowSet::default()
        };
        let mut available = config.max_response_bytes.saturating_sub(2);
        while self
            .client
            .next_row_cursor()
            .await
            .map_err(statement_failure)?
        {
            if output.rows.len() == config.max_rows {
                output.truncated = true;
                return Ok(output);
            }
            let Some(row) = values::row(
                &mut self.client,
                &output.columns,
                available.saturating_sub(3),
            )
            .await?
            else {
                output.truncated = true;
                return Ok(output);
            };
            let size = serde_json::to_vec(&row)
                .map_err(|_| DatabaseFailure::protocol())?
                .len()
                + 1;
            match available.checked_sub(size) {
                Some(remaining) => {
                    available = remaining;
                    output.rows.push(row);
                }
                None => {
                    output.truncated = true;
                    return Ok(output);
                }
            }
        }
        if self
            .client
            .advance_to_rows()
            .await
            .map_err(statement_failure)?
        {
            return Err(DatabaseFailure::protocol());
        }
        Ok(output)
    }
}

fn commit_unknown(diagnostic: Option<(u32, u8, i32)>) -> DatabaseFailure {
    let kind = if diagnostic.is_some() {
        FailureKind::Availability
    } else {
        FailureKind::Transport
    };
    let mut failure = DatabaseFailure::retry(kind, "SQL Server did not confirm COMMIT");
    failure.diagnostic = diagnostic;
    failure
}

fn seconds(duration: Duration) -> u32 {
    duration
        .as_nanos()
        .div_ceil(1_000_000_000)
        .min(u128::from(u32::MAX)) as u32
}

fn statement_failure(error: mssql_tds::error::Error) -> DatabaseFailure {
    DatabaseFailure::from_driver(&error, false)
}
