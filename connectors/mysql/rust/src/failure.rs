// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{Failure, FailureKind};
use mysql_async::{DriverError, Error, IoError, ServerError};

pub(crate) struct DatabaseFailure {
    pub(crate) branch: Option<&'static str>,
    pub(crate) kind: FailureKind,
    pub(crate) message: String,
    pub(crate) sql_state: Option<String>,
    pub(crate) error_number: Option<u16>,
}

impl DatabaseFailure {
    pub(crate) fn defect(kind: FailureKind, message: &str) -> Self {
        Self::new(Some("defect"), kind, message.into())
    }

    pub(crate) fn protocol() -> Self {
        Self::new(
            Some("invalidResponse"),
            FailureKind::Protocol,
            "MySQL returned a response the connector could not decode".into(),
        )
    }

    pub(crate) fn limit(kind: FailureKind, message: &str) -> Self {
        Self::new(Some("limitExceeded"), kind, message.into())
    }

    pub(crate) fn proves_rollback(error: &Error) -> bool {
        matches!(error, Error::Server(server) if matches!(server.code, 1205 | 1213)
            || server.state == "40001" || server.state.starts_with("23"))
    }

    pub(crate) fn commit_unknown(error: Option<&Error>) -> Self {
        let mut failure = Self::retry(
            FailureKind::Transport,
            "MySQL did not confirm the COMMIT outcome",
        );
        if let Some(Error::Server(server)) = error {
            let classified = Self::from_server(server);
            failure.kind = FailureKind::Availability;
            failure.sql_state = classified.sql_state;
            failure.error_number = classified.error_number;
        }
        failure
    }

    pub(crate) fn retry(kind: FailureKind, message: &str) -> Self {
        Self::new(None, kind, message.into())
    }

    pub(crate) fn from_driver(error: &Error, connecting: bool) -> Self {
        match error {
            Error::Server(error) => Self::from_server(error),
            Error::Driver(DriverError::NoClientSslFlagFromServer) => Self::new(
                Some("providerRejected"),
                FailureKind::ProviderRejection,
                "MySQL does not offer the required TLS".into(),
            ),
            Error::Driver(
                DriverError::CleartextPluginDisabled
                | DriverError::MysqlOldPasswordDisabled
                | DriverError::UnknownAuthPlugin { .. },
            )
            | Error::Io(IoError::Tls(_)) => Self::new(
                Some("providerRejected"),
                FailureKind::Authentication,
                "MySQL TLS negotiation or authentication plugin is unsupported".into(),
            ),
            Error::Driver(
                DriverError::StmtParamsMismatch { .. }
                | DriverError::StmtParamsNumberExceedsLimit { .. }
                | DriverError::MixedParams
                | DriverError::Params(_),
            ) => Self::defect(
                FailureKind::Validation,
                "MySQL positional parameter count differs",
            ),
            Error::Driver(DriverError::PacketTooLarge) => Self::new(
                Some("invalidResponse"),
                FailureKind::ResponseTooLarge,
                "MySQL reply exceeded the packet bound".into(),
            ),
            Error::Io(_)
            | Error::Driver(DriverError::ConnectionClosed | DriverError::PacketOutOfOrder) => {
                if connecting {
                    Self::retry(FailureKind::Availability, "MySQL did not connect in time")
                } else {
                    Self::retry(
                        FailureKind::Transport,
                        "MySQL connection ended during the statement",
                    )
                }
            }
            _ => Self::protocol(),
        }
    }

    fn from_server(error: &ServerError) -> Self {
        let state = &error.state;
        let number = error.code;
        let (branch, kind) = match number {
            1205 | 1213 => (None, FailureKind::Conflict),
            1021 | 1037 | 1040 | 1041 | 1053 | 1158..=1161 | 1203 | 1615 | 1637 | 1927 | 4031 => {
                (None, FailureKind::Availability)
            }
            1226 => (Some("providerRejected"), FailureKind::QuotaExhausted),
            1045 | 1129 | 1130 | 1251 | 1698 | 1820 | 1862 | 3118 | 3159 | 4151 => {
                (Some("providerRejected"), FailureKind::Authentication)
            }
            1044 | 1142 | 1143 | 1227 | 1290 | 1370 | 1792 | 1836 => {
                (Some("providerRejected"), FailureKind::Authorization)
            }
            1049 | 1054 | 1109 | 1146 | 1305 => (Some("providerRejected"), FailureKind::NotFound),
            3819 | 4025 => (Some("providerRejected"), FailureKind::Conflict),
            1317 | 1969 | 3024 => (Some("providerRejected"), FailureKind::Availability),
            1235 | 1295 | 1366 => (Some("providerRejected"), FailureKind::Validation),
            _ if state == "40001" => (None, FailureKind::Conflict),
            _ if state.starts_with("08") => (None, FailureKind::Transport),
            _ if state.starts_with("28") => (Some("providerRejected"), FailureKind::Authentication),
            _ if state == "25006" => (Some("providerRejected"), FailureKind::Authorization),
            _ if state.starts_with("42S") => (Some("providerRejected"), FailureKind::NotFound),
            _ if state.starts_with("23") => (Some("providerRejected"), FailureKind::Conflict),
            _ if ["22", "42", "0A"]
                .iter()
                .any(|prefix| state.starts_with(prefix)) =>
            {
                (Some("providerRejected"), FailureKind::Validation)
            }
            _ => (Some("providerRejected"), FailureKind::ProviderRejection),
        };
        let mut message = format!("MySQL returned error {number}");
        let sql_state = (state.len() == 5
            && state
                .bytes()
                .all(|byte| byte.is_ascii_uppercase() || byte.is_ascii_digit()))
        .then(|| state.clone());
        if let Some(state) = &sql_state {
            message.push_str(&format!(" (SQLSTATE {state})"));
        }
        if matches!(number, 1317 | 1969 | 3024) {
            message.push_str("; the statement exceeded statementTimeout or was interrupted");
        }
        Self {
            branch,
            kind,
            message,
            sql_state,
            error_number: Some(number),
        }
    }

    pub(crate) fn into_sdk(self, operation: &str) -> Failure {
        Failure::new(self.kind, "mysql", operation, self.message)
    }

    fn new(branch: Option<&'static str>, kind: FailureKind, message: String) -> Self {
        Self {
            branch,
            kind,
            message,
            sql_state: None,
            error_number: None,
        }
    }
}
