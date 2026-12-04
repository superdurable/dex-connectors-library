// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Column, Config, SslMode, failure::DatabaseFailure, statement::BoundStatement,
    values::BoundedRows,
};
use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk::FailureKind;
use pq_sys::{ExecStatusType::*, PGconn, PGresult, PostgresPollingStatusType::*, *};
use std::{
    ffi::{CStr, CString, c_char, c_void},
    io::{self, Write},
    ptr::{self, NonNull},
    time::{Duration, Instant},
};

pub(crate) struct Session {
    connection: NonNull<PGconn>,
    deadline: Instant,
}

// SAFETY: libpq connections may move between threads and each Session has one owner.
unsafe impl Send for Session {}

pub(crate) enum CommitFailure {
    RolledBack(DatabaseFailure),
    Unknown(DatabaseFailure),
}

impl Session {
    pub(crate) fn connect(config: &Config, password: &str) -> Result<Self, DatabaseFailure> {
        let deadline = Instant::now() + config.connect_timeout;
        let roots = trust_roots(config.ssl_mode)?;
        let roots_path = roots.path()?;
        let mut settings = String::new();
        let port = config.port.to_string();
        for (attribute, value) in [
            ("host", config.host.as_str()),
            ("hostaddr", ""),
            ("port", &port),
            ("dbname", &config.database),
            ("user", &config.user),
            ("password", password),
            ("sslmode", config.ssl_mode.as_str()),
            ("sslrootcert", &roots_path),
            ("sslcertmode", "disable"),
            ("sslnegotiation", "postgres"),
            ("gssencmode", "disable"),
            ("target_session_attrs", "any"),
            ("client_encoding", "UTF8"),
            ("application_name", "dex-postgresql-connector"),
            ("options", ""),
        ] {
            use std::fmt::Write;
            write!(settings, "{attribute}='").expect("writing to a string cannot fail");
            for character in value.chars() {
                if matches!(character, '\\' | '\'') {
                    settings.push('\\');
                }
                settings.push(character);
            }
            settings.push_str("' ");
        }
        let settings = CString::new(settings).map_err(|_| {
            DatabaseFailure::defect(
                FailureKind::Validation,
                "PostgreSQL connection settings contain NUL",
            )
        })?;
        // SAFETY: libpq copies the NUL-terminated settings during this call.
        let connection = NonNull::new(unsafe { PQconnectStart(settings.as_ptr()) })
            .ok_or_else(DatabaseFailure::transport)?;
        let mut session = Self {
            connection,
            deadline,
        };
        let connection = session.connection.as_ptr();
        // SAFETY: the no-op callback is static and does not dereference either argument.
        unsafe { PQsetNoticeProcessor(connection, Some(discard_notice), ptr::null_mut()) };
        // SAFETY: this connection belongs exclusively to the session.
        if unsafe { PQstatus(connection) } == ConnStatusType::CONNECTION_BAD {
            return Err(session.connection_failure());
        }
        let mut status = PGRES_POLLING_WRITING;
        loop {
            match status {
                PGRES_POLLING_FAILED => return Err(session.connection_failure()),
                PGRES_POLLING_OK => break,
                PGRES_POLLING_READING => session
                    .wait(true, false)
                    .map_err(|_| session.connection_failure())?,
                PGRES_POLLING_WRITING => session
                    .wait(false, true)
                    .map_err(|_| session.connection_failure())?,
                PGRES_POLLING_ACTIVE => {}
            }
            // SAFETY: this connection belongs exclusively to the session.
            status = unsafe { PQconnectPoll(connection) };
        }
        // SAFETY: the established connection remains exclusively owned.
        if unsafe { PQsetnonblocking(connection, 1) } != 0 {
            return Err(DatabaseFailure::transport());
        }
        session.deadline = Instant::now() + config.statement_timeout + Duration::from_secs(5);
        Ok(session)
    }

    pub(crate) fn run_statement(
        &self,
        config: &Config,
        statement: &BoundStatement,
        read_only: bool,
    ) -> Result<(Vec<Column>, BoundedRows), DatabaseFailure> {
        self.begin(config.statement_timeout, read_only)?;
        let columns = statement.describe(&self.prepare(statement)?)?;
        let rows = BoundedRows::read(
            self.execute(statement)?,
            &columns,
            config.max_rows,
            config.max_response_bytes,
        )?;
        Ok((columns, rows))
    }

    fn begin(&self, timeout: Duration, read_only: bool) -> Result<(), DatabaseFailure> {
        let begin = if read_only {
            "begin transaction read only"
        } else {
            "begin"
        };
        let timeout_ms = timeout.as_nanos().div_ceil(1_000_000);
        let settings = CString::new(format!(
            "{begin}; set local statement_timeout = {timeout_ms}; \
             set local idle_in_transaction_session_timeout = 30000; set local timezone = 'UTC'; \
             set local datestyle = 'ISO, MDY'; set local intervalstyle = 'iso_8601'; \
             set local bytea_output = 'hex'; set local extra_float_digits = 3"
        ))
        .expect("transaction settings cannot contain NUL");
        let connection = self.connection.as_ptr();
        self.check_deadline()?;
        // SAFETY: the connection and NUL-terminated settings are live until the call returns.
        let sent = unsafe { PQsendQuery(connection, settings.as_ptr()) };
        self.stream_after_send(sent)?.finish(PGRES_COMMAND_OK)?;
        Ok(())
    }

    fn prepare(&self, statement: &BoundStatement) -> Result<ResultSet, DatabaseFailure> {
        let connection = self.connection.as_ptr();
        let name = c"dex_statement".as_ptr();
        self.check_deadline()?;
        // SAFETY: the SQL and name are live C strings. A null array lets PostgreSQL infer types.
        let sent =
            unsafe { PQsendPrepare(connection, name, statement.sql.as_ptr(), 0, ptr::null()) };
        self.stream_after_send(sent)?.finish(PGRES_COMMAND_OK)?;
        self.check_deadline()?;
        // SAFETY: the connection and the static C string are live.
        let sent = unsafe { PQsendDescribePrepared(connection, name) };
        self.stream_after_send(sent)?.finish(PGRES_COMMAND_OK)
    }

    fn execute(&self, statement: &BoundStatement) -> Result<Results<'_>, DatabaseFailure> {
        let values = statement
            .parameters
            .iter()
            .map(|value| value.as_ref().map_or(ptr::null(), |text| text.as_ptr()))
            .collect::<Vec<_>>();
        let connection = self.connection.as_ptr();
        self.check_deadline()?;
        // SAFETY: values stores live NUL-terminated strings or NULL. Both formats are text.
        let sent = unsafe {
            PQsendQueryPrepared(
                connection,
                c"dex_statement".as_ptr(),
                values.len() as i32,
                values.as_ptr(),
                ptr::null(),
                ptr::null(),
                0,
            )
        };
        if sent != 1 {
            return Err(DatabaseFailure::transport());
        }
        // SAFETY: the query is pending and no input processing has started.
        if unsafe { PQsetSingleRowMode(connection) } != 1 {
            return Err(DatabaseFailure::invalid_response());
        }
        self.stream_after_send(sent)
    }

    pub(crate) fn commit(&mut self, fence_deadline: Option<Instant>) -> Result<(), CommitFailure> {
        if let Some(deadline) = fence_deadline {
            self.deadline = self.deadline.min(deadline);
        }
        let connection = self.connection.as_ptr();
        self.check_deadline().map_err(CommitFailure::RolledBack)?;
        // SAFETY: the connection belongs to the session and is live.
        if unsafe { PQstatus(connection) } != ConnStatusType::CONNECTION_OK {
            return Err(CommitFailure::RolledBack(DatabaseFailure::transport()));
        }
        // SAFETY: the command is a static C string and the session owns the connection.
        let sent = unsafe { PQsendQuery(connection, c"COMMIT".as_ptr()) };
        let result = self
            .stream_after_send(sent)
            .and_then(|mut results| results.next()?.ok_or_else(DatabaseFailure::transport));
        match result {
            Ok(result) if result.status() == PGRES_COMMAND_OK => match result.command_tag() {
                Some("COMMIT") => Ok(()),
                Some("ROLLBACK") => Err(CommitFailure::RolledBack(
                    DatabaseFailure::commit_rolled_back(),
                )),
                _ => Err(CommitFailure::Unknown(DatabaseFailure::commit_unknown(
                    None,
                ))),
            },
            Err(error)
                if error.sql_state.as_ref().is_some_and(|state| {
                    state != "40003" && (state.starts_with("23") || state.starts_with("40"))
                }) =>
            {
                Err(CommitFailure::RolledBack(error))
            }
            Err(error) => Err(CommitFailure::Unknown(DatabaseFailure::commit_unknown(
                error.sql_state,
            ))),
            Ok(_) => Err(CommitFailure::Unknown(DatabaseFailure::commit_unknown(
                None,
            ))),
        }
    }

    pub(crate) fn receipt_metadata(&self) -> impl Iterator<Item = (String, String)> {
        let connection = self.connection.as_ptr();
        // SAFETY: parameter status points into the live connection.
        let version = unsafe { text_at(PQparameterStatus(connection, c"server_version".as_ptr())) };
        // SAFETY: the connection still belongs to this session.
        let pid = unsafe { PQbackendPID(connection) };
        [
            Some(("backendPid".into(), pid.to_string())),
            version
                .filter(|version| {
                    !version.is_empty()
                        && version.len() <= 128
                        && version.bytes().all(|byte| (0x20..=0x7e).contains(&byte))
                })
                .map(|version| ("serverVersion".into(), version.into())),
        ]
        .into_iter()
        .flatten()
    }

    fn stream_after_send(&self, sent: i32) -> Result<Results<'_>, DatabaseFailure> {
        if sent != 1 {
            return Err(DatabaseFailure::transport());
        }
        let connection = self.connection.as_ptr();
        loop {
            self.check_deadline()?;
            // SAFETY: libpq owns the connection and its send buffer.
            match unsafe { PQflush(connection) } {
                0 => return Ok(Results(self)),
                1 => {
                    self.wait(true, true)?;
                    // SAFETY: libpq owns the connection and its receive buffer.
                    if unsafe { PQconsumeInput(connection) } != 1 {
                        return Err(DatabaseFailure::transport());
                    }
                }
                _ => return Err(DatabaseFailure::transport()),
            }
        }
    }

    fn check_deadline(&self) -> Result<Duration, DatabaseFailure> {
        let remaining = self.deadline.saturating_duration_since(Instant::now());
        if remaining.is_zero() {
            Err(DatabaseFailure::transport())
        } else {
            Ok(remaining)
        }
    }

    fn wait(&self, read: bool, write: bool) -> Result<(), DatabaseFailure> {
        let micros = self.check_deadline()?.as_micros() as i64;
        // SAFETY: the socket belongs to the live connection and is not closed concurrently.
        let ready = unsafe {
            PQsocketPoll(
                PQsocket(self.connection.as_ptr()),
                i32::from(read),
                i32::from(write),
                PQgetCurrentTimeUSec() + micros.max(1),
            )
        };
        if ready <= 0 {
            return Err(DatabaseFailure::transport());
        }
        Ok(())
    }

    fn connection_failure(&self) -> DatabaseFailure {
        // SAFETY: the error message is read while the live connection is borrowed.
        let diagnostic = unsafe { text_at(PQerrorMessage(self.connection.as_ptr())) };
        DatabaseFailure::connecting(diagnostic.unwrap_or_default())
    }
}

impl Drop for Session {
    fn drop(&mut self) {
        // SAFETY: the owned connection is finished once, even if startup failed.
        unsafe { PQfinish(self.connection.as_ptr()) };
    }
}

pub(crate) struct Results<'a>(&'a Session);

impl Results<'_> {
    pub(crate) fn next(&mut self) -> Result<Option<ResultSet>, DatabaseFailure> {
        let connection = self.0.connection.as_ptr();
        loop {
            self.0.check_deadline()?;
            // SAFETY: this session owns the connection; results are independently owned.
            if unsafe { PQisBusy(connection) } == 0 {
                let result = NonNull::new(unsafe { PQgetResult(connection) }).map(ResultSet);
                if let Some(result) = &result {
                    result.check_status()?;
                }
                return Ok(result);
            }
            self.0.wait(true, false)?;
            // SAFETY: this session owns the connection.
            if unsafe { PQconsumeInput(connection) } != 1 {
                return Err(DatabaseFailure::transport());
            }
        }
    }

    fn finish(mut self, expected: ExecStatusType) -> Result<ResultSet, DatabaseFailure> {
        let mut last = None;
        while let Some(result) = self.next()? {
            if result.status() != expected {
                return Err(DatabaseFailure::invalid_response());
            }
            last = Some(result);
        }
        last.ok_or_else(DatabaseFailure::transport)
    }
}

pub(crate) struct ResultSet(NonNull<PGresult>);

impl ResultSet {
    pub(crate) fn status(&self) -> ExecStatusType {
        // SAFETY: this object owns the PGresult.
        unsafe { PQresultStatus(self.0.as_ptr()) }
    }

    pub(crate) fn parameter_count(&self) -> usize {
        // SAFETY: this object owns the PGresult.
        unsafe { PQnparams(self.0.as_ptr()) as usize }
    }

    pub(crate) fn column_count(&self) -> i32 {
        // SAFETY: this object owns the PGresult.
        unsafe { PQnfields(self.0.as_ptr()) }
    }

    pub(crate) fn column(&self, index: i32) -> Option<(&str, u32)> {
        // SAFETY: index comes from 0..column_count and the result owns the column name.
        unsafe {
            Some((
                text_at(PQfname(self.0.as_ptr(), index))?,
                PQftype(self.0.as_ptr(), index),
            ))
        }
    }

    pub(crate) fn single_row_value(&self, index: i32) -> Option<&[u8]> {
        let result = self.0.as_ptr();
        // SAFETY: callers use this only for a single-row result and a valid column index.
        unsafe {
            if PQgetisnull(result, 0, index) == 1 {
                return None;
            }
            Some(std::slice::from_raw_parts(
                PQgetvalue(result, 0, index).cast(),
                PQgetlength(result, 0, index) as usize,
            ))
        }
    }

    pub(crate) fn command_tag(&self) -> Option<&str> {
        // SAFETY: libpq returns a string owned by this live result.
        unsafe { text_at(PQcmdStatus(self.0.as_ptr())) }
    }

    pub(crate) fn rows_affected(&self) -> Option<i64> {
        // SAFETY: libpq returns a string owned by this live result.
        let count = unsafe { text_at(PQcmdTuples(self.0.as_ptr())) }?;
        if count.is_empty() {
            Some(0)
        } else {
            count.parse().ok()
        }
    }

    fn check_status(&self) -> Result<(), DatabaseFailure> {
        match self.status() {
            PGRES_COMMAND_OK | PGRES_SINGLE_TUPLE | PGRES_TUPLES_OK => Ok(()),
            PGRES_FATAL_ERROR | PGRES_NONFATAL_ERROR => {
                // SAFETY: SQLSTATE is borrowed only while the result remains live.
                let state = unsafe {
                    text_at(PQresultErrorField(
                        self.0.as_ptr(),
                        i32::from(PG_DIAG_SQLSTATE),
                    ))
                }
                .filter(|state| {
                    state.len() == 5
                        && state
                            .bytes()
                            .all(|byte| byte.is_ascii_uppercase() || byte.is_ascii_digit())
                });
                Err(state.map_or_else(DatabaseFailure::transport, |state| {
                    DatabaseFailure::server(state.into())
                }))
            }
            _ => Err(DatabaseFailure::invalid_response()),
        }
    }
}

impl Drop for ResultSet {
    fn drop(&mut self) {
        // SAFETY: the result is cleared exactly once.
        unsafe { PQclear(self.0.as_ptr()) };
    }
}

unsafe fn text_at<'a>(text: *const c_char) -> Option<&'a str> {
    if text.is_null() {
        return None;
    }
    // SAFETY: callers supply a live, NUL-terminated libpq string and bound its lifetime.
    unsafe { CStr::from_ptr(text) }.to_str().ok()
}

unsafe extern "C" fn discard_notice(_: *mut c_void, _: *const c_char) {}

enum TrustRoots {
    Disabled,
    Absent(tempfile::TempDir),
    Configured(std::path::PathBuf),
    Native(tempfile::NamedTempFile),
}

impl TrustRoots {
    fn path(&self) -> Result<String, DatabaseFailure> {
        let path = match self {
            Self::Disabled => return Ok(String::new()),
            Self::Absent(directory) => {
                return path_string(&directory.path().join("unused-root.pem"));
            }
            Self::Configured(path) => path.as_path(),
            Self::Native(file) => file.path(),
        };
        path_string(path)
    }
}

fn trust_roots(mode: SslMode) -> Result<TrustRoots, DatabaseFailure> {
    let roots = match mode {
        SslMode::Disable => return Ok(TrustRoots::Disabled),
        SslMode::Require => tempfile::tempdir().map(TrustRoots::Absent),
        SslMode::VerifyCa | SslMode::VerifyFull => {
            if let Some(path) = std::env::var_os("PGSSLROOTCERT").filter(|path| !path.is_empty()) {
                return Ok(TrustRoots::Configured(path.into()));
            }
            store_native_roots().map(TrustRoots::Native)
        }
    };
    roots.map_err(|_| {
        DatabaseFailure::defect(
            FailureKind::Authentication,
            "PostgreSQL TLS trust roots could not be loaded",
        )
    })
}

fn store_native_roots() -> io::Result<tempfile::NamedTempFile> {
    let mut bundle = tempfile::NamedTempFile::new()?;
    let certificates = rustls_native_certs::load_native_certs();
    if certificates.certs.is_empty() {
        return Err(io::Error::other("native certificate store is empty"));
    }
    for cert in certificates.certs {
        let encoded = STANDARD.encode(cert);
        writeln!(bundle, "-----BEGIN CERTIFICATE-----")?;
        for line in encoded.as_bytes().chunks(64) {
            bundle.write_all(line)?;
            bundle.write_all(b"\n")?;
        }
        writeln!(bundle, "-----END CERTIFICATE-----")?;
    }
    bundle.flush()?;
    Ok(bundle)
}

fn path_string(path: &std::path::Path) -> Result<String, DatabaseFailure> {
    path.to_str().map(str::to_owned).ok_or_else(|| {
        DatabaseFailure::defect(
            FailureKind::Validation,
            "PostgreSQL TLS root certificate path must be UTF-8",
        )
    })
}
