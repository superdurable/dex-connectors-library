// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{Failure, FailureKind};

pub(crate) struct DatabaseFailure {
    pub(crate) branch: Option<&'static str>,
    pub(crate) sql_state: Option<String>,
    kind: FailureKind,
    message: String,
}

impl DatabaseFailure {
    pub(crate) fn defect(kind: FailureKind, message: impl Into<String>) -> Self {
        Self::new(Some("defect"), kind, message)
    }

    pub(crate) fn limit(kind: FailureKind, message: &'static str) -> Self {
        Self::new(Some("limitExceeded"), kind, message)
    }

    pub(crate) fn commit_unknown(state: Option<String>) -> Self {
        let (kind, message) = match &state {
            Some(state) => (
                FailureKind::Availability,
                format!(
                    "PostgreSQL returned SQLSTATE {state} during COMMIT and the outcome is unknown"
                ),
            ),
            None => (
                FailureKind::Transport,
                "PostgreSQL disconnected while committing and the outcome is unknown".into(),
            ),
        };
        Self {
            branch: None,
            sql_state: state,
            kind,
            message,
        }
    }

    pub(crate) fn commit_rolled_back() -> Self {
        Self::rejected(
            FailureKind::ProviderRejection,
            "PostgreSQL rolled back the transaction at COMMIT",
        )
    }

    pub(crate) fn invalid_response() -> Self {
        Self::new(
            Some("invalidResponse"),
            FailureKind::Protocol,
            "PostgreSQL returned text the connector could not decode",
        )
    }

    pub(crate) fn retry(kind: FailureKind, message: &'static str) -> Self {
        Self::new(None, kind, message)
    }

    pub(crate) fn transport() -> Self {
        Self::retry(
            FailureKind::Transport,
            "PostgreSQL disconnected or the call deadline passed",
        )
    }

    pub(crate) fn connecting(diagnostic: &str) -> Self {
        let (kind, message) = if diagnostic.contains("password authentication failed") {
            let mut failure = Self::rejected(
                FailureKind::Authentication,
                "PostgreSQL refused the password",
            );
            failure.sql_state = Some("28P01".into());
            return failure;
        } else if diagnostic.contains("no pg_hba.conf entry") {
            let mut failure = Self::rejected(
                FailureKind::Authentication,
                "PostgreSQL refused authorization",
            );
            failure.sql_state = Some("28000".into());
            return failure;
        } else if diagnostic.contains("database ") && diagnostic.contains(" does not exist") {
            let mut failure =
                Self::rejected(FailureKind::NotFound, "PostgreSQL database was not found");
            failure.sql_state = Some("3D000".into());
            return failure;
        } else if diagnostic.contains("certificate") {
            (
                FailureKind::Authentication,
                "PostgreSQL certificate verification failed",
            )
        } else if diagnostic.contains("server does not support SSL") {
            (
                FailureKind::ProviderRejection,
                "PostgreSQL does not offer the required TLS",
            )
        } else if diagnostic.contains("could not translate host name")
            && !diagnostic.contains("Temporary failure")
        {
            (
                FailureKind::NotFound,
                "PostgreSQL host name does not resolve",
            )
        } else {
            return Self::retry(
                FailureKind::Availability,
                "PostgreSQL is unreachable or did not connect in time",
            );
        };
        Self::rejected(kind, message)
    }

    pub(crate) fn server(sql_state: String) -> Self {
        use FailureKind::*;
        let (branch, kind) = match &sql_state[..] {
            "40001" | "40P01" | "55P03" => (None, Conflict),
            "57P01" | "57P02" | "57P03" => (None, Availability),
            _ if sql_state.starts_with("53") || sql_state.starts_with("58") => (None, Availability),
            _ if sql_state.starts_with("08") => (None, Transport),
            "28000" | "28P01" => (Some("providerRejected"), Authentication),
            "42501" | "25006" => (Some("providerRejected"), Authorization),
            "3D000" | "3F000" | "42P01" | "42703" | "42704" | "42883" => {
                (Some("providerRejected"), NotFound)
            }
            "57014" => (Some("providerRejected"), Availability),
            _ if sql_state.starts_with("23") => (Some("providerRejected"), Conflict),
            _ if ["22", "42", "0A"]
                .iter()
                .any(|class| sql_state.starts_with(class)) =>
            {
                (Some("providerRejected"), Validation)
            }
            _ => (Some("providerRejected"), ProviderRejection),
        };
        let message = if sql_state == "57014" {
            "PostgreSQL returned SQLSTATE 57014 when the statement exceeded statementTimeout or was canceled".into()
        } else {
            format!("PostgreSQL returned SQLSTATE {sql_state}")
        };
        let mut failure = Self::new(branch, kind, message);
        failure.sql_state = Some(sql_state);
        failure
    }

    pub(crate) fn into_sdk(self, operation: &'static str) -> Failure {
        Failure::new(self.kind, "postgresql", operation, self.message)
    }

    fn rejected(kind: FailureKind, message: &'static str) -> Self {
        Self::new(Some("providerRejected"), kind, message)
    }

    fn new(branch: Option<&'static str>, kind: FailureKind, message: impl Into<String>) -> Self {
        Self {
            branch,
            sql_state: None,
            kind,
            message: message.into(),
        }
    }
}
