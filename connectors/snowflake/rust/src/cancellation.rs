// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions::CancelStatement};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, Rfc3339NanoTimestamp,
    ValidationError, providerhttp,
};
use serde::{Deserialize, Serialize};
use std::{sync::Arc, time::SystemTime};

const OPERATION: &str = "cancelStatement";

/// Identifies a submitted statement by its Snowflake handle.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CancelStatementInput {
    /// UUID-shaped handle returned by submission.
    pub statement_handle: String,
}

/// Snowflake accepted cancellation of the indicated statement.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct StatementCancellation {
    /// UUID-shaped handle that was canceled.
    pub statement_handle: String,
}

/// Cancellation bound to a Snowflake client.
pub struct CancelStatementOperation(pub(crate) Arc<Client>);

impl Mutation for CancelStatementOperation {
    type Input = CancelStatementInput;
    type Output = StatementCancellation;

    fn definition(&self) -> MutationDefinition {
        CancelStatement::definition()
    }

    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let failure = |kind, message: &str| Failure::new(kind, "snowflake", OPERATION, message);
        let defect = |kind, message| {
            MutationAttempt::branch(
                "defect",
                StatementCancellation::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let handle = &input.statement_handle;
        if !valid_handle(handle) {
            return defect(
                FailureKind::Validation,
                "statementHandle must be the UUID-shaped handle submitStatement returned",
            );
        }

        let key = form_urlencoded::Serializer::new(String::new())
            .append_pair("requestId", call.idempotency_key.as_str())
            .finish();
        let path = format!("/api/v2/statements/{handle}/cancel?{key}");
        let response = match self.0.send(call, "POST", &path, Some(b"{}".to_vec())) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return defect(
                    FailureKind::Authentication,
                    "Snowflake connection credentials are invalid",
                );
            }
            Err(kind) => {
                let message = if kind == FailureKind::Availability {
                    "Snowflake connection credentials are temporarily unavailable"
                } else {
                    "The Snowflake SQL API request failed"
                };
                return MutationAttempt::retry(failure(kind, message), 0.0);
            }
        };

        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let body = response.read_prefix((1 << 20) + 1);
        let complete = body.as_ref().is_ok_and(|bytes| bytes.len() <= 1 << 20);
        let details = body
            .ok()
            .and_then(|bytes| {
                serde_json::from_slice::<Status>(&bytes[..bytes.len().min(1 << 20)]).ok()
            })
            .unwrap_or_default();
        let receipt = details.receipt(call, handle);
        if status == 200
            || (status == 422
                && complete
                && details.code.as_deref() != Some("000709")
                && call.attempt().unwrap_or(1) > 1)
        {
            return MutationAttempt::branch(
                "canceled",
                StatementCancellation {
                    statement_handle: handle.clone(),
                },
                receipt,
                None,
            );
        }
        let message = details.message(status);
        if matches!(status, 429 | 500 | 502 | 503 | 504) {
            let kind = if status == 429 {
                FailureKind::RateLimit
            } else {
                FailureKind::Availability
            };
            return MutationAttempt::retry(failure(kind, &message), delay);
        }
        if complete && matches!(status, 400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422) {
            return MutationAttempt::branch(
                "providerRejected",
                StatementCancellation::default(),
                receipt,
                Some(failure(details.failure_kind(status), &message)),
            );
        }
        MutationAttempt::retry(failure(FailureKind::Availability, &message), 0.0)
    }
}

/// Build the cancellation Step with named connection and branch targets.
pub fn new_cancel_statement_step<I>(
    config: MutationStepConfig<I, CancelStatementOperation>,
) -> Result<MutationStep<I, CancelStatementOperation>, ValidationError> {
    if config.connection.provider != "snowflake" {
        return Err(ValidationError::new(
            "Snowflake connection provider differs",
        ));
    }
    MutationStep::new(config)
}

pub(crate) fn valid_handle(handle: &str) -> bool {
    handle.len() == 36
        && handle.bytes().enumerate().all(|(index, value)| {
            if matches!(index, 8 | 13 | 18 | 23) {
                value == b'-'
            } else {
                value.is_ascii_hexdigit()
            }
        })
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(crate) struct Status {
    code: Option<String>,
    sql_state: Option<String>,
}

impl Status {
    fn code(&self) -> Option<&str> {
        self.code
            .as_deref()
            .filter(|code| code.len() == 6 && code.bytes().all(|byte| byte.is_ascii_digit()))
    }

    fn sql_state(&self) -> Option<&str> {
        self.sql_state.as_deref().filter(|state| {
            state.len() == 5
                && state
                    .bytes()
                    .all(|byte| byte.is_ascii_digit() || byte.is_ascii_uppercase())
        })
    }

    pub(crate) fn receipt(&self, call: &Call<'_>, handle: &str) -> Receipt {
        let mut receipt = Receipt {
            call_id: call.id.clone(),
            idempotency_key: call.idempotency_key.clone(),
            provider: "snowflake".into(),
            provider_object_id: handle.into(),
            observed_at: Rfc3339NanoTimestamp::from_system_time_utc(SystemTime::now()),
            ..Receipt::default()
        };
        if let Some(code) = self.code() {
            receipt.metadata.insert("code".into(), code.into());
        }
        if let Some(state) = self.sql_state() {
            receipt.metadata.insert("sqlState".into(), state.into());
        }
        receipt
    }

    pub(crate) fn message(&self, status: u16) -> String {
        let mut message = format!("Snowflake returned HTTP {status}");
        if let Some(code) = self.code() {
            message.push_str(&format!(" with code {code}"));
        }
        if let Some(state) = self.sql_state() {
            message.push_str(&format!(" and SQLSTATE {state}"));
        }
        if status == 408 || self.code() == Some("000604") {
            message.push_str("; the statement exceeded statementTimeoutSeconds or was canceled");
        } else if (300..400).contains(&status) {
            message.push_str("; the connector never follows redirects, so check accountIdentifier");
        }
        message
    }

    pub(crate) fn failure_kind(&self, status: u16) -> FailureKind {
        match status {
            400 => FailureKind::Validation,
            401 => FailureKind::Authentication,
            403 => FailureKind::Authorization,
            404 => FailureKind::NotFound,
            408 => FailureKind::Availability,
            422 => match (self.code(), self.sql_state().unwrap_or("")) {
                (Some("000709"), _) | (_, "02000") => FailureKind::NotFound,
                (Some("000604"), _) | (_, "57014") => FailureKind::Availability,
                (_, "42501") => FailureKind::Authorization,
                (_, state) if state.starts_with("28") => FailureKind::Authentication,
                (_, state) if state.starts_with("23") => FailureKind::Conflict,
                (_, state)
                    if ["22", "42", "07"]
                        .iter()
                        .any(|prefix| state.starts_with(prefix)) =>
                {
                    FailureKind::Validation
                }
                _ => FailureKind::ProviderRejection,
            },
            300..=399 => FailureKind::Protocol,
            _ => FailureKind::ProviderRejection,
        }
    }
}
