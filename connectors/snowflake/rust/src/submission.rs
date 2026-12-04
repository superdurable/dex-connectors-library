// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, StatementParameter,
    bindings::encode_bindings,
    cancellation::{Status, WriteResponse, valid_handle},
    generated_definitions::SubmitStatement,
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Receipt, Rfc3339NanoTimestamp,
    ValidationError, providerhttp,
};
use serde::{Deserialize, Serialize};
use serde_json::json;
use std::{
    fmt,
    io::{self, Read},
    sync::Arc,
    time::{Duration, UNIX_EPOCH},
};

const OPERATION: &str = "submitStatement";
const RESPONSE_LIMIT: usize = 256 << 20;

/// One SQL statement with question-mark placeholders and ordered parameter bindings.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default)]
pub struct SubmitStatementInput {
    /// Application-authored SQL text. Use placeholders for runtime values.
    pub statement: String,
    /// Ordered values for placeholders outside quoted text and comments.
    pub parameters: Vec<StatementParameter>,
}

/// An accepted asynchronous submission and its provider identity.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct StatementSubmission {
    /// UUID-shaped Snowflake handle for reading or canceling the statement.
    pub statement_handle: String,
    /// Creation time from Snowflake when available.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub submitted_at: Option<Rfc3339NanoTimestamp>,
}

/// Asynchronous statement submission bound to a Snowflake client.
pub struct SubmitStatementOperation(pub(crate) Arc<Client>);

impl Mutation for SubmitStatementOperation {
    type Input = SubmitStatementInput;
    type Output = StatementSubmission;

    fn definition(&self) -> MutationDefinition {
        SubmitStatement::definition()
    }

    fn idempotency_key(&self, id: &CallId, _: &Self::Input) -> IdempotencyKey {
        IdempotencyKey::new(id.as_str())
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        let failure = |kind, message: &str| Failure::new(kind, "snowflake", OPERATION, message);
        let defect = |kind, message| {
            MutationAttempt::branch(
                "defect",
                StatementSubmission::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let bindings = match encode_bindings(&input.statement, &input.parameters) {
            Ok(bindings) => bindings,
            Err(error) => return defect(FailureKind::Validation, &error.to_string()),
        };
        let request_id = call.idempotency_key.as_str();
        if !valid_handle(request_id) {
            return defect(
                FailureKind::LocalDefect,
                "the Step's idempotency key is not a UUID, so it cannot be Snowflake's requestId",
            );
        }
        let request = request_body(&self.0, input, bindings);
        let path = format!("/api/v2/statements?async=true&requestId={request_id}&retry=true");
        let mut response = match self.0.send(call, "POST", &path, Some(request)) {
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
        if !matches!(response.status(), 200 | 202) {
            let outcome = WriteResponse::read(response);
            let handle = outcome
                .details
                .statement_handle
                .as_deref()
                .filter(|handle| valid_handle(handle))
                .unwrap_or("")
                .to_owned();
            return outcome.failure(call, OPERATION, StatementSubmission::default(), &handle);
        }
        let acknowledged = read_acknowledgment(&mut response).ok().and_then(|status| {
            let statement_handle = status
                .statement_handle
                .clone()
                .filter(|handle| valid_handle(handle))?;
            let receipt = status.receipt(call, &statement_handle);
            let submitted_at = created_at(status.created_on);
            Some((
                StatementSubmission {
                    statement_handle,
                    submitted_at,
                },
                receipt,
            ))
        });
        match acknowledged {
            Some((submission, receipt)) => {
                MutationAttempt::branch("submitted", submission, receipt, None)
            }
            None => MutationAttempt::retry(
                failure(
                    FailureKind::Protocol,
                    "Snowflake accepted the request but its response held no readable statement handle",
                ),
                0.0,
            ),
        }
    }
}

/// Create the submission Step with named connection and branch targets.
pub fn new_submit_statement_step<I>(
    config: MutationStepConfig<I, SubmitStatementOperation>,
) -> Result<MutationStep<I, SubmitStatementOperation>, ValidationError> {
    if config.connection.provider != "snowflake" {
        return Err(ValidationError::new(
            "Snowflake connection provider differs",
        ));
    }
    MutationStep::new(config)
}

fn request_body(
    client: &Client,
    input: &SubmitStatementInput,
    bindings: serde_json::Map<String, serde_json::Value>,
) -> Vec<u8> {
    let config = &client.config;
    let timeout = if config.statement_timeout_seconds == 0 {
        3600
    } else {
        config.statement_timeout_seconds
    };
    let mut document = json!({"statement":input.statement,"timeout":timeout,"parameters":{"MULTI_STATEMENT_COUNT":"1"}});
    for (field, value) in [
        ("warehouse", &config.warehouse),
        ("database", &config.database),
        ("schema", &config.schema),
        ("role", &config.role),
    ] {
        if !value.is_empty() {
            document[field] = json!(value);
        }
    }
    if !bindings.is_empty() {
        document["bindings"] = bindings.into();
    }
    document.to_string().into_bytes()
}

fn read_acknowledgment(
    response: &mut providerhttp::ProviderHttpResponse,
) -> Result<Status, Box<dyn std::error::Error>> {
    let compressed = response
        .headers()
        .get("Content-Encoding")
        .is_some_and(|encoding| encoding.eq_ignore_ascii_case("gzip"));
    let body = providerhttp::read_bounded_body(response, RESPONSE_LIMIT)?;
    if compressed {
        let decoder = flate2::read::MultiGzDecoder::new(body.as_slice());
        let mut stream = decoder.take((RESPONSE_LIMIT + 1) as u64);
        let value: Acknowledgment = serde_json::from_reader(&mut stream)?;
        if stream.limit() == 0 {
            return Err(io::Error::other("Snowflake response exceeds body limit").into());
        }
        Ok(value.0)
    } else {
        // Ignored response fields are skipped by serde without retaining result rows.
        Ok(serde_json::from_slice::<Acknowledgment>(&body)?.0)
    }
}

struct Acknowledgment(Status);

impl<'de> Deserialize<'de> for Acknowledgment {
    fn deserialize<D: serde::Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        struct AcknowledgmentVisitor;
        impl<'de> serde::de::Visitor<'de> for AcknowledgmentVisitor {
            type Value = Acknowledgment;
            fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
                formatter.write_str("a Snowflake submission acknowledgment object")
            }
            fn visit_map<M: serde::de::MapAccess<'de>>(
                self,
                mut fields: M,
            ) -> Result<Self::Value, M::Error> {
                let mut status = Status::default();
                while let Some(key) = fields.next_key::<String>()? {
                    match key.as_str() {
                        "statementHandle" => status.statement_handle = fields.next_value()?,
                        "createdOn" => status.created_on = fields.next_value()?,
                        "code" => status.code = fields.next_value()?,
                        "sqlState" => status.sql_state = fields.next_value()?,
                        "data" => {
                            fields.next_value::<Option<SkippedArray>>()?;
                        }
                        "stats" | "resultSetMetaData" => {
                            fields.next_value::<Option<SkippedObject>>()?;
                        }
                        _ => {
                            fields.next_value::<serde::de::IgnoredAny>()?;
                        }
                    }
                }
                Ok(Acknowledgment(status))
            }
        }
        deserializer.deserialize_map(AcknowledgmentVisitor)
    }
}

struct SkippedArray;

impl<'de> Deserialize<'de> for SkippedArray {
    fn deserialize<D: serde::Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        struct ArrayVisitor;
        impl<'de> serde::de::Visitor<'de> for ArrayVisitor {
            type Value = SkippedArray;
            fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
                formatter.write_str("an array of rows")
            }
            fn visit_seq<S: serde::de::SeqAccess<'de>>(
                self,
                mut rows: S,
            ) -> Result<Self::Value, S::Error> {
                while rows.next_element::<serde::de::IgnoredAny>()?.is_some() {}
                Ok(SkippedArray)
            }
        }
        deserializer.deserialize_seq(ArrayVisitor)
    }
}

struct SkippedObject;

impl<'de> Deserialize<'de> for SkippedObject {
    fn deserialize<D: serde::Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        struct ObjectVisitor;
        impl<'de> serde::de::Visitor<'de> for ObjectVisitor {
            type Value = SkippedObject;
            fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
                formatter.write_str("a Snowflake metadata object")
            }
            fn visit_map<M: serde::de::MapAccess<'de>>(
                self,
                mut fields: M,
            ) -> Result<Self::Value, M::Error> {
                use serde::de::IgnoredAny;
                while fields.next_entry::<IgnoredAny, IgnoredAny>()?.is_some() {}
                Ok(SkippedObject)
            }
        }
        deserializer.deserialize_map(ObjectVisitor)
    }
}

pub(crate) fn created_at(milliseconds: Option<i64>) -> Option<Rfc3339NanoTimestamp> {
    let millis = u64::try_from(milliseconds?)
        .ok()
        .filter(|value| *value > 0)?;
    UNIX_EPOCH
        .checked_add(Duration::from_millis(millis))
        .map(Rfc3339NanoTimestamp::from_system_time_utc)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::{Cursor, Write};

    #[test]
    fn compressed_acknowledgment_skips_result_rows() {
        let body=br#"{"data":[["unused column"]],"statementHandle":"00000000-0000-4000-8000-000000000003","createdOn":1767225600123}"#;
        let mut gzip = flate2::write::GzEncoder::new(Vec::new(), flate2::Compression::fast());
        gzip.write_all(body).unwrap();
        let headers =
            providerhttp::ResponseHeaders::new(vec![("Content-Encoding".into(), "gzip".into())]);
        let mut response = providerhttp::ProviderHttpResponse::new(
            200,
            headers,
            Box::new(Cursor::new(gzip.finish().unwrap())),
        );
        let status = read_acknowledgment(&mut response).unwrap();
        assert_eq!(
            status.statement_handle.as_deref(),
            Some("00000000-0000-4000-8000-000000000003")
        );
        assert_eq!(
            created_at(status.created_on).unwrap().as_wire_str(),
            "2026-01-01T00:00:00.123Z"
        );
    }

    #[test]
    fn rejects_malformed_acknowledgment_even_with_valid_handle() {
        for body in [
            r#"{"statementHandle":"00000000-0000-4000-8000-000000000003","data":{}}"#,
            r#"{"statementHandle":"00000000-0000-4000-8000-000000000003"}[]"#,
            r#"[null,null,"00000000-0000-4000-8000-000000000003",null]"#,
        ] {
            assert!(serde_json::from_str::<Acknowledgment>(body).is_err());
        }
    }
}
