// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Config, RowSet, SslMode, StatementExecution, failure::DatabaseFailure,
    statement::BoundStatement, values,
};
use dex_connectors_sdk::FailureKind;
use mysql_async::{Conn, DriverError, Error, OptsBuilder, SslOpts, prelude::Queryable};
use std::{
    env, fs,
    net::IpAddr,
    time::{Duration, Instant},
};

const PINNED_SQL_MODE: &str = "ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION";
const MAXIMUM_PACKET_BYTES: usize = (17 << 20) + (64 << 10);

pub(crate) struct Session {
    connection: Conn,
    connection_id: u64,
    server_version: String,
}

pub(crate) enum CommitFailure {
    RolledBack(DatabaseFailure),
    Unknown(DatabaseFailure),
}

pub(crate) fn on_database_thread<T: Send>(
    run: impl FnOnce(tokio::runtime::Runtime) -> T + Send,
) -> Result<T, DatabaseFailure> {
    // Dex can call a synchronous Step from a Tokio thread.
    std::thread::scope(|scope| {
        let unavailable = |_| {
            DatabaseFailure::retry(
                FailureKind::Availability,
                "MySQL database executor is unavailable",
            )
        };
        let task = std::thread::Builder::new()
            .name("mysql-operation".into())
            .spawn_scoped(scope, move || {
                let executor = tokio::runtime::Builder::new_current_thread()
                    .enable_all()
                    .build()
                    .map_err(unavailable)?;
                Ok(run(executor))
            })
            .map_err(unavailable)?;
        task.join()
            .unwrap_or_else(|panic| std::panic::resume_unwind(panic))
    })
}

pub(crate) fn call_budget(config: &Config) -> Duration {
    config.connect_timeout + config.statement_timeout + Duration::from_secs(5)
}

impl Session {
    pub(crate) async fn connect(config: &Config, password: &str) -> Result<Self, DatabaseFailure> {
        let mut options = OptsBuilder::default()
            .db_name(Some(config.database.as_str()))
            .user(Some(config.user.as_str()))
            .pass(Some(password))
            .prefer_socket(false)
            .stmt_cache_size(0usize)
            .enable_cleartext_plugin(false)
            .secure_auth(true)
            .client_found_rows(false)
            .max_allowed_packet(Some(MAXIMUM_PACKET_BYTES))
            .wait_timeout(Some(30))
            .connect_attribute("program_name", "dex-mysql-connector")
            .ssl_opts(tls_options(config.ssl_mode)?);
        if config.host.starts_with('/') {
            options = options.socket(Some(config.host.as_str()));
        } else {
            options = options
                .ip_or_hostname(config.host.as_str())
                .tcp_port(config.port);
            if config.ssl_mode == SslMode::Disable && config.host == "localhost" {
                options = options.resolved_ips(Some(vec![
                    IpAddr::from([127, 0, 0, 1]),
                    IpAddr::from(std::net::Ipv6Addr::LOCALHOST),
                ]));
            }
        }
        let mut connection = tokio::time::timeout(config.connect_timeout, Conn::new(options))
            .await
            .map_err(|_| {
                DatabaseFailure::retry(FailureKind::Availability, "MySQL did not connect in time")
            })?
            .map_err(|error| DatabaseFailure::from_driver(&error, true))?;
        let (connection_id, server_version) = connection
            .query_first::<(u64, String), _>("SELECT CONNECTION_ID(), VERSION()")
            .await
            .map_err(statement_failure)?
            .ok_or_else(DatabaseFailure::protocol)?;
        let mut session = Self {
            connection,
            connection_id,
            server_version,
        };
        session.configure(config.statement_timeout).await?;
        Ok(session)
    }

    pub(crate) async fn read(
        &mut self,
        settings: &Config,
        statement: BoundStatement<'_>,
    ) -> Result<RowSet, DatabaseFailure> {
        self.begin(true).await?;
        self.run_statement(settings, statement).await
    }

    pub(crate) async fn write(
        &mut self,
        settings: &Config,
        statement: BoundStatement<'_>,
        max_rows_affected: Option<i64>,
    ) -> Result<StatementExecution, DatabaseFailure> {
        self.begin(false).await?;
        let rows = self.run_statement(settings, statement).await?;
        if rows.truncated {
            return Err(DatabaseFailure::limit(
                FailureKind::ResponseTooLarge,
                "MySQL rolled back because RETURNING rows exceeded maxRows or maxResponseBytes",
            ));
        }
        let (affected, id, warnings) = self
            .connection
            .query_first::<(i64, u64, i64), _>(
                "SELECT ROW_COUNT(), LAST_INSERT_ID(), @@warning_count",
            )
            .await
            .map_err(statement_failure)?
            .ok_or_else(DatabaseFailure::protocol)?;
        if affected < -1 || warnings < 0 {
            return Err(DatabaseFailure::protocol());
        }
        let affected = if affected == -1 {
            rows.rows.len() as i64
        } else {
            affected
        };
        if max_rows_affected.is_some_and(|limit| affected > limit) {
            return Err(DatabaseFailure::limit(
                FailureKind::Conflict,
                "MySQL rolled back because the statement exceeded maxRowsAffected",
            ));
        }
        Ok(StatementExecution {
            rows_affected: affected,
            last_insert_id: id.to_string(),
            warning_count: warnings,
            columns: rows.columns,
            rows: rows.rows,
        })
    }

    pub(crate) async fn commit(&mut self, deadline: Instant) -> Result<(), CommitFailure> {
        if Instant::now() >= deadline {
            return Err(CommitFailure::RolledBack(DatabaseFailure::retry(
                FailureKind::Transport,
                "MySQL call ended before COMMIT was sent",
            )));
        }
        match tokio::time::timeout_at(deadline.into(), self.connection.query_drop("COMMIT")).await {
            Ok(Ok(())) => Ok(()),
            Ok(Err(error)) if DatabaseFailure::proves_rollback(&error) => {
                Err(CommitFailure::RolledBack(statement_failure(error)))
            }
            Ok(Err(error)) => Err(CommitFailure::Unknown(DatabaseFailure::commit_unknown(
                Some(&error),
            ))),
            Err(_) => Err(CommitFailure::Unknown(DatabaseFailure::commit_unknown(
                None,
            ))),
        }
    }

    async fn begin(&mut self, read_only: bool) -> Result<(), DatabaseFailure> {
        let statement = if read_only {
            "START TRANSACTION READ ONLY"
        } else {
            "START TRANSACTION"
        };
        self.connection
            .query_drop(statement)
            .await
            .map_err(statement_failure)
    }

    async fn run_statement(
        &mut self,
        settings: &Config,
        statement: BoundStatement<'_>,
    ) -> Result<RowSet, DatabaseFailure> {
        let prepared = self
            .connection
            .prep(statement.sql)
            .await
            .map_err(statement_failure)?;
        if usize::from(prepared.num_params()) != statement.parameter_count {
            return Err(DatabaseFailure::defect(
                FailureKind::Validation,
                "MySQL positional parameter count differs",
            ));
        }
        // COM_STMT_PREPARE accepts only one statement. SQL from input never enters a text query.
        let mut result = self
            .connection
            .exec_iter(&prepared, statement.values)
            .await
            .map_err(statement_failure)?;
        let mut output = RowSet {
            columns: values::columns(result.columns_ref())?,
            ..RowSet::default()
        };
        let mut bytes = 2u64;
        loop {
            let row = match result.next().await {
                Ok(Some(row)) => row,
                Ok(None) => break,
                Err(Error::Driver(DriverError::PacketTooLarge)) => {
                    output.truncated = true;
                    return Ok(output);
                }
                Err(error) => return Err(statement_failure(error)),
            };
            if output.rows.len() == settings.max_rows {
                output.truncated = true;
                return Ok(output);
            }
            let row = values::decode_row(&output.columns, row)?;
            bytes += serde_json::to_vec(&row)
                .map_err(|_| DatabaseFailure::protocol())?
                .len() as u64
                + 1;
            if bytes > settings.max_response_bytes as u64 {
                output.truncated = true;
                return Ok(output);
            }
            output.rows.push(row);
        }
        // A result that stops at a bound is dropped with its connection, without draining.
        if !result.is_empty() {
            return Err(DatabaseFailure::protocol());
        }
        Ok(output)
    }

    pub(crate) fn receipt_metadata(&self) -> impl Iterator<Item = (String, String)> + '_ {
        let safe_version = self.server_version.len() <= 128
            && !self.server_version.is_empty()
            && self
                .server_version
                .bytes()
                .all(|byte| (0x20..=0x7e).contains(&byte));
        [("connectionId".into(), self.connection_id.to_string())]
            .into_iter()
            .chain(safe_version.then(|| ("serverVersion".into(), self.server_version.clone())))
    }

    async fn configure(&mut self, statement_timeout: Duration) -> Result<(), DatabaseFailure> {
        let lock_seconds = statement_timeout.as_nanos().div_ceil(1_000_000_000);
        let timeout = if self.server_version.to_ascii_lowercase().contains("mariadb") {
            format!(
                "max_statement_time = {:.6}",
                statement_timeout.as_secs_f64()
            )
        } else {
            format!(
                "max_execution_time = {}",
                statement_timeout.as_nanos().div_ceil(1_000_000)
            )
        };
        self.connection.query_drop(format!(
            "SET SESSION time_zone = '+00:00', sql_mode = '{PINNED_SQL_MODE}', wait_timeout = 30, \
             innodb_lock_wait_timeout = {lock_seconds}, lock_wait_timeout = {lock_seconds}, {timeout}"
        )).await.map_err(statement_failure)
    }
}

fn tls_options(mode: SslMode) -> Result<Option<SslOpts>, DatabaseFailure> {
    match mode {
        SslMode::Disable => Ok(None),
        SslMode::Require => Ok(Some(
            SslOpts::default()
                .with_danger_accept_invalid_certs(true)
                .with_danger_skip_domain_validation(true),
        )),
        SslMode::VerifyCa | SslMode::VerifyIdentity => {
            let mut options =
                SslOpts::default().with_danger_skip_domain_validation(mode == SslMode::VerifyCa);
            if let Some(path) = env::var_os("MYSQL_SSL_CA").filter(|value| !value.is_empty()) {
                let roots = fs::read(path).map_err(|_| {
                    DatabaseFailure::defect(
                        FailureKind::Validation,
                        "The MySQL Worker CA file is unreadable",
                    )
                })?;
                options = options
                    .with_disable_built_in_roots(true)
                    .with_root_certs(vec![roots.into()]);
            }
            Ok(Some(options))
        }
    }
}

fn statement_failure(error: Error) -> DatabaseFailure {
    DatabaseFailure::from_driver(&error, false)
}
