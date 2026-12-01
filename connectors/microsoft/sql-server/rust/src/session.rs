// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Config, Encryption, RowSet, failure::DatabaseFailure, statement::BoundStatement, values,
};
use dex_connectors_sdk::FailureKind;
use mssql_tds::{
    connection::{
        client_context::{ClientContext, TdsAuthenticationMethod},
        tds_client::{ResultSet, TdsClient},
    },
    connection_provider::tds_connection_provider::TdsConnectionProvider,
    core::EncryptionSetting,
    datatypes::column_values::ColumnValues,
    message::transaction_management::TransactionIsolationLevel,
};
use std::time::Duration;

const SETTINGS: &str = "SET LANGUAGE us_english; SET DATEFORMAT ymd; SET XACT_ABORT ON; SET NOCOUNT OFF; \
    SET IMPLICIT_TRANSACTIONS OFF; SET ANSI_NULLS ON; SET ANSI_PADDING ON; SET ANSI_WARNINGS ON; \
    SET ARITHABORT ON; SET CONCAT_NULL_YIELDS_NULL ON; SET QUOTED_IDENTIFIER ON; \
    SET NUMERIC_ROUNDABORT OFF; SET TRANSACTION ISOLATION LEVEL READ COMMITTED; ";

pub(crate) struct Session {
    client: TdsClient,
    process_id: Option<u32>,
    server_version: Option<String>,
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
        self.configure(config).await?;
        self.client
            .begin_transaction(TransactionIsolationLevel::ReadCommitted, None)
            .await
            .map_err(statement_failure)?;
        tokio::time::timeout(config.statement_timeout, self.run_query(config, statement))
            .await
            .map_err(|_| DatabaseFailure::statement_timeout())?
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

    async fn run_query(
        &mut self,
        config: &Config,
        statement: BoundStatement,
    ) -> Result<RowSet, DatabaseFailure> {
        self.client
            .execute_sp_executesql(statement.sql, statement.parameters, ())
            .await
            .map_err(statement_failure)?;
        if !self.client.on_rows()
            && !self
                .client
                .advance_to_rows()
                .await
                .map_err(statement_failure)?
        {
            return Err(DatabaseFailure::defect(
                FailureKind::Validation,
                "SQL Server query requires one result set",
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

fn seconds(duration: Duration) -> u32 {
    duration
        .as_nanos()
        .div_ceil(1_000_000_000)
        .min(u128::from(u32::MAX)) as u32
}

fn statement_failure(error: mssql_tds::error::Error) -> DatabaseFailure {
    DatabaseFailure::from_driver(&error, false)
}
