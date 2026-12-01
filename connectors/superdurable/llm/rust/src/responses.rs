// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connectors_sdk::{
    providerhttp::{EventStreamError, ServerSentEventReader, read_error_tokens},
    textgen::Usage,
};
use serde_json::Value;
use std::io::Read;

/// Provider fields decoded before portable branch selection and credential checks.
pub struct DecodedResponse {
    /// Non-reasoning output, or accumulated deltas if the terminal event omits message content.
    pub text: String,
    /// Provider model echo.
    pub served_model: String,
    /// Provider's response ID.
    pub response_id: String,
    /// Provider status or the reason given for an incomplete response.
    pub provider_finish_reason: String,
    /// Whether any message content was a refusal.
    pub is_refusal: bool,
    /// Token counts as reported.
    pub usage: Usage,
}

/// Distinguishes protocol failures, interrupted streams and provider-reported error codes.
#[derive(Debug)]
pub enum DecodeError {
    /// Invalid response JSON or an incompatible field type.
    InvalidResponse,
    /// EOF before the provider protocol’s terminal event.
    UnexpectedEnd,
    /// A provider event reader exceeded its limit or the transport failed.
    Stream(EventStreamError),
    /// Sanitized tokens from a provider error envelope.
    Reported(Vec<String>),
    /// The caller could not accept an output delta.
    DeltaWrite,
}

impl std::fmt::Display for DecodeError {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::InvalidResponse => formatter.write_str("invalid provider response payload"),
            Self::UnexpectedEnd => {
                formatter.write_str("provider stream ended before its terminal event")
            }
            Self::Stream(error) => error.fmt(formatter),
            Self::Reported(_) => formatter.write_str("provider reported a generation error"),
            Self::DeltaWrite => formatter.write_str("could not write a response delta"),
        }
    }
}
impl std::error::Error for DecodeError {}
/// Decode a complete Responses object. A provider error inside a successful HTTP response
/// follows the same error classification path as a failed terminal event.
pub fn decode_body(body: &[u8]) -> Result<DecodedResponse, DecodeError> {
    let value: Value = serde_json::from_slice(body).map_err(|_| DecodeError::InvalidResponse)?;
    let output = decode_output(&value, String::new())?;
    if !value["error"].is_null() {
        return Err(DecodeError::Reported(read_error_tokens(
            body,
            &["/error/type", "/error/code"],
        )));
    }
    Ok(output)
}

/// Consume events through the terminal response. Forward each text delta in arrival order.
pub fn decode_stream<R: Read>(
    reader: &mut ServerSentEventReader<R>,
    mut write_delta: impl FnMut(&str) -> Result<(), DecodeError>,
) -> Result<DecodedResponse, DecodeError> {
    let mut text = String::new();
    while let Some(event) = reader.read_event().map_err(DecodeError::Stream)? {
        let data = event.data.as_bytes();
        let envelope: Value =
            serde_json::from_slice(data).map_err(|_| DecodeError::InvalidResponse)?;
        object(&envelope)?;
        match string(&envelope["type"])? {
            "response.output_text.delta" => {
                let delta = string(&envelope["delta"])?;
                write_delta(delta)?;
                text.push_str(delta);
            }
            "response.completed" | "response.incomplete" => {
                return decode_output(&envelope["response"], text);
            }
            "response.failed" => {
                return Err(DecodeError::Reported(read_error_tokens(
                    data,
                    &["/response/error/code"],
                )));
            }
            "error" => {
                return Err(DecodeError::Reported(read_error_tokens(
                    data,
                    &["/code", "/error/type", "/error/code"],
                )));
            }
            _ => (),
        }
    }
    Err(DecodeError::UnexpectedEnd)
}

fn decode_output(response: &Value, fallback: String) -> Result<DecodedResponse, DecodeError> {
    object(response)?;
    let usage = &response["usage"];
    let input = &usage["input_tokens_details"];
    let output = &usage["output_tokens_details"];
    let details = &response["incomplete_details"];
    for node in [usage, input, output, details] {
        object(node)?;
    }
    let mut text = String::new();
    let mut has_content = false;
    let mut is_refusal = false;
    for item in array(&response["output"])? {
        object(item)?;
        let reasoning = string(&item["type"])? == "reasoning";
        for part in array(&item["content"])? {
            object(part)?;
            let part_type = string(&part["type"])?;
            let part_text = string(&part["text"])?;
            string(&part["refusal"])?;
            if reasoning {
                continue;
            }
            match part_type {
                "output_text" => {
                    text.push_str(part_text);
                    has_content = true;
                }
                "refusal" => {
                    is_refusal = true;
                    has_content = true;
                }
                _ => (),
            }
        }
    }
    let status = string(&response["status"])?;
    let reason = string(&details["reason"])?;
    Ok(DecodedResponse {
        text: if has_content { text } else { fallback },
        served_model: string(&response["model"])?.into(),
        response_id: string(&response["id"])?.into(),
        provider_finish_reason: if status == "incomplete" && !reason.is_empty() {
            reason
        } else {
            status
        }
        .into(),
        is_refusal,
        usage: Usage {
            input_tokens: count(&usage["input_tokens"])?,
            cached_input_tokens: count(&input["cached_tokens"])?,
            output_tokens: count(&usage["output_tokens"])?,
            reasoning_tokens: count(&output["reasoning_tokens"])?,
            total_tokens: count(&usage["total_tokens"])?,
        },
    })
}
pub(crate) fn object(value: &Value) -> Result<(), DecodeError> {
    if value.is_null() || value.is_object() {
        Ok(())
    } else {
        Err(DecodeError::InvalidResponse)
    }
}
pub(crate) fn array(value: &Value) -> Result<&[Value], DecodeError> {
    if value.is_null() {
        Ok(&[])
    } else {
        value
            .as_array()
            .map(Vec::as_slice)
            .ok_or(DecodeError::InvalidResponse)
    }
}
pub(crate) fn string(value: &Value) -> Result<&str, DecodeError> {
    if value.is_null() {
        Ok("")
    } else {
        value.as_str().ok_or(DecodeError::InvalidResponse)
    }
}
pub(crate) fn count(value: &Value) -> Result<i64, DecodeError> {
    if value.is_null() {
        Ok(0)
    } else {
        value.as_i64().ok_or(DecodeError::InvalidResponse)
    }
}

/// Classify an HTTP error or a reported error inside a successful response. With no status,
/// only status-independent provider tokens can determine the outcome.
pub fn classify_error(
    status: Option<u16>,
    tokens: &[String],
) -> dex_connectors_sdk::textgen::ErrorOutcome {
    use dex_connectors_sdk::{FailureKind, textgen::ErrorOutcome};
    let has = |token: &str| tokens.iter().any(|s| s == token);
    if status == Some(429)
        && [
            "insufficient_quota",
            "credit_balance_exhausted",
            "organization_spend_limit_exceeded",
            "project_spend_limit_exceeded",
            "organization_usage_limit_exceeded",
        ]
        .into_iter()
        .any(has)
    {
        return ErrorOutcome::ProviderRejected(FailureKind::QuotaExhausted);
    }
    if [
        "misalignment_policy_violation",
        "bio_policy",
        "cyber_policy",
    ]
    .into_iter()
    .any(has)
    {
        return ErrorOutcome::Blocked;
    }
    if status == Some(501) {
        return ErrorOutcome::ProviderRejected(FailureKind::ProviderRejection);
    }
    if has("server_error") {
        return ErrorOutcome::Retry(FailureKind::Availability);
    }
    if has("rate_limit_exceeded") {
        return ErrorOutcome::Retry(FailureKind::RateLimit);
    }
    status.map_or(
        ErrorOutcome::InvalidResponse,
        ErrorOutcome::from_http_status,
    )
}
