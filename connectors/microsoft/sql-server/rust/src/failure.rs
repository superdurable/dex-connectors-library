// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{Failure, FailureKind};
use mssql_tds::error::Error;

pub(crate) struct DatabaseFailure {
    pub(crate) branch: Option<&'static str>,
    pub(crate) kind: FailureKind,
    message: String,
    pub(crate) diagnostic: Option<(u32, u8, i32)>,
}

impl DatabaseFailure {
    pub(crate) fn new(branch: Option<&'static str>, kind: FailureKind, message: &str) -> Self {
        Self {
            branch,
            kind,
            message: message.into(),
            diagnostic: None,
        }
    }

    pub(crate) fn defect(kind: FailureKind, message: &str) -> Self {
        Self::new(Some("defect"), kind, message)
    }

    pub(crate) fn protocol() -> Self {
        Self::new(
            Some("invalidResponse"),
            FailureKind::Protocol,
            "SQL Server returned a response the connector could not decode",
        )
    }

    pub(crate) fn retry(kind: FailureKind, message: &str) -> Self {
        Self::new(None, kind, message)
    }

    pub(crate) fn statement_timeout() -> Self {
        Self::new(
            Some("providerRejected"),
            FailureKind::Availability,
            "SQL Server statement exceeded statementTimeout",
        )
    }

    pub(crate) fn into_sdk(self, operation: &str) -> Failure {
        Failure::new(self.kind, "microsoft-sql-server", operation, self.message)
    }

    pub(crate) fn from_driver(error: &Error, connecting: bool) -> Self {
        match error {
            Error::SqlServerError { diagnostics } => {
                let Some(server) = diagnostics.errors.first() else {
                    return Self::protocol();
                };
                let (branch, kind) = match server.number {
                    1205 | 1222 | 3960 | 3961 => (None, FailureKind::Conflict),
                    615 | 701 | 926 | 1101 | 1105 | 4221 | 6005 | 8628 | 8645 | 8651 | 9002
                    | 10922 | 10928 | 10929 | 10936 | 18401 | 40197 | 40501 | 40613 | 49918
                    | 49919 | 49920 => (None, FailureKind::Availability),
                    18452 | 18456 | 18470 | 18486 | 18487 | 18488 | 40532 | 40615 => {
                        (Some("providerRejected"), FailureKind::Authentication)
                    }
                    229 | 230 | 262 | 297 | 916 | 3906 | 40617 => {
                        (Some("providerRejected"), FailureKind::Authorization)
                    }
                    207 | 208 | 2812 | 4060 | 4064 | 4104 => {
                        (Some("providerRejected"), FailureKind::NotFound)
                    }
                    515 | 547 | 2601 | 2627 | 3902 | 3903 => {
                        (Some("providerRejected"), FailureKind::Conflict)
                    }
                    102 | 137 | 156 | 241 | 242 | 245 | 266 | 334 | 574 | 2628 | 8003 | 8114
                    | 8115 | 8134 | 8152 => (Some("providerRejected"), FailureKind::Validation),
                    40544 | 40549 | 40550 | 40551 | 40552 | 40553 => {
                        (Some("providerRejected"), FailureKind::QuotaExhausted)
                    }
                    _ if server.class >= 20 => (None, FailureKind::Transport),
                    _ => (Some("providerRejected"), FailureKind::ProviderRejection),
                };
                let mut failure = Self::new(
                    branch,
                    kind,
                    &format!("SQL Server returned error {}", server.number),
                );
                failure.diagnostic = Some((server.number, server.state, server.class));
                failure
            }
            Error::TlsError(_) | Error::TlsHandshakeError { .. } => Self::new(
                Some("providerRejected"),
                FailureKind::Authentication,
                "SQL Server certificate verification or TLS negotiation failed",
            ),
            Error::TimeoutError(_) if !connecting => Self::statement_timeout(),
            Error::Io(_)
            | Error::ConnectionClosed(_)
            | Error::ConnectionError(_)
            | Error::TimeoutError(_)
                if connecting =>
            {
                Self::retry(
                    FailureKind::Availability,
                    "SQL Server did not connect in time",
                )
            }
            Error::Io(_) | Error::ConnectionClosed(_) => Self::retry(
                FailureKind::Transport,
                "SQL Server connection ended during the statement",
            ),
            _ => Self::protocol(),
        }
    }
}
