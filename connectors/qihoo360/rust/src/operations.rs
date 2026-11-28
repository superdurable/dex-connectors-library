// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Generate a bounded text response from Qihoo360.
pub struct GenerateTextOperation(pub(crate) Arc<Client>);
impl Query for GenerateTextOperation {
    type Input = GenerateTextInput;
    type Output = GenerateTextOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GenerateText::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "qihoo360", "generateText", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GenerateTextOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Qihoo360 request failed"), delay);
        if input.prompt.trim().is_empty()
            || input.prompt.len() > 65536
            || !(0..=4096).contains(&input.max_output_tokens)
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid prompt or output token limit",
            );
        }
        let mut response = match self.0.send(call, input) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Connection credentials unavailable",
                );
            }
            Err(kind) => return retry(kind, 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if status == 429 {
            return retry(FailureKind::RateLimit, delay);
        }
        if status == 408 || status >= 500 {
            return retry(FailureKind::Availability, delay);
        }
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
                "Provider rejected the generation request",
            );
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Availability, 0.0),
        };
        let wire: ProviderFields = match serde_json::from_str(&String::from_utf8_lossy(&body)) {
            Ok(wire) => wire,
            Err(_) => {
                return failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Invalid completion envelope",
                );
            }
        };
        if let Ok(Some(code)) = wire.value::<i64>("code") {
            match code {
                0 => {}
                1003 => return retry(FailureKind::Availability, delay),
                1005 | 10133 => return retry(FailureKind::RateLimit, delay),
                1002 => {
                    return failed(
                        "providerRejected",
                        FailureKind::Authentication,
                        "Provider rejected the API key",
                    );
                }
                _ => {
                    return failed(
                        "providerRejected",
                        FailureKind::ProviderRejection,
                        "Provider rejected the request",
                    );
                }
            }
        }
        let Some((branch, output)) = decode_generation(&wire) else {
            return failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid text completion",
            );
        };
        let rejection = (branch == "blocked").then(|| {
            failure(
                FailureKind::ProviderRejection,
                "Provider blocked the text response",
            )
        });
        QueryAttempt::branch(branch, output, Receipt::default(), rejection)
    }
}
/// Bind the generateText Query to the provider connection and its branch targets.
pub fn new_generate_text_step<Input>(
    config: QueryStepConfig<Input, GenerateTextOperation>,
) -> Result<QueryStep<Input, GenerateTextOperation>, ValidationError> {
    if config.connection.provider != "qihoo360" {
        return Err(ValidationError::new("Qihoo360 provider differs"));
    }
    QueryStep::new(config)
}

fn decode_generation(wire: &ProviderFields) -> Option<(&'static str, GenerateTextOutput)> {
    let response_id = wire.value::<String>("id").ok()??;
    let model = wire.value::<String>("model").ok()??;
    let choices = wire.value::<Vec<ProviderFields>>("choices").ok()??;
    if response_id.is_empty() || model.is_empty() || choices.len() != 1 {
        return None;
    }
    let choice = choices.first()?;
    let message = choice.value::<ProviderFields>("message").ok()??;
    if message.value::<String>("role").ok()?? != "assistant"
        || message
            .value::<serde_json::Value>("tool_calls")
            .ok()?
            .is_some()
    {
        return None;
    }
    let usage = wire
        .value::<ProviderFields>("usage")
        .ok()?
        .unwrap_or_default();
    let count = |name| {
        let n = usage.value::<i64>(name).ok()?.unwrap_or_default();
        (n >= 0).then_some(n)
    };
    let usage = TokenUsage {
        prompt_tokens: count("prompt_tokens")?,
        completion_tokens: count("completion_tokens")?,
        total_tokens: count("total_tokens")?,
    };
    let finish_reason = choice
        .value::<String>("finish_reason")
        .ok()?
        .unwrap_or_default();
    let text = message.value::<String>("content").ok()?.unwrap_or_default();
    let branch = match finish_reason.as_str() {
        "stop" | "" if !text.is_empty() => "generated",
        "length" => "truncated",
        "sensitive" | "content_filter" => "blocked",
        _ => return None,
    };
    Some((
        branch,
        GenerateTextOutput {
            text,
            model,
            response_id,
            finish_reason,
            usage,
        },
    ))
}
