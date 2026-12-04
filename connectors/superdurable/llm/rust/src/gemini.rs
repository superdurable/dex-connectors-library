// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Gemini generateContent requests and non-streaming responses.
use crate::{
    responses::{DecodeError, DecodedResponse, array, count, object, string},
    schema_constraints::transform_keywords,
};
use dex_connectors_sdk::{
    ValidationError,
    providerhttp::read_error_tokens,
    textgen::{ModelIdRule, TextGenerationRequest, Usage},
};
use serde_json::{Value, json};

/// Encode a synchronous generateContent request and return its validated model path and JSON body.
pub fn encode_request(
    input: &TextGenerationRequest,
    connection_model: &str,
) -> Result<(String, Value), ValidationError> {
    input.validate_portable_request()?;
    let model = ModelIdRule::PathSegment.resolve(&input.model, connection_model)?;
    let contents:Vec<_>=input.messages.iter().map(|turn|json!({"role":if turn.role=="assistant"{"model"}else{"user"},"parts":[{"text":turn.text}]})).collect();
    let mut body = json!({"contents":contents});
    if !input.instructions.is_empty() {
        body["systemInstruction"] = json!({"parts":[{"text":input.instructions}]});
    }
    let mut config = json!({});
    if let Some(temp) = input.temperature {
        if !(0.0..=2.0).contains(&temp) {
            return Err(ValidationError::new(
                "temperature is unsupported for the selected model",
            ));
        }
        config["temperature"] = if temp.fract() == 0.0 {
            (temp as i64).into()
        } else {
            temp.into()
        };
    }
    if input.max_output_tokens > 0 {
        config["maxOutputTokens"] = input.max_output_tokens.into();
    }
    if !input.reasoning_effort.is_empty() {
        let supports_minimal = !([
            "gemini-3.7-flash",
            "gemini-3.8-flash",
            "gemini-3-pro",
            "gemini-3.1-pro",
        ]
        .iter()
        .any(|p| model.starts_with(p))
            && !model.contains("-lite")
            || matches!(model.as_str(), "gemini-flash-latest" | "gemini-pro-latest"));
        let effort = input.reasoning_effort.as_str();
        if model.starts_with("gemini-1.")
            || model.starts_with("gemini-2.")
            || !(matches!(effort, "low" | "medium" | "high")
                || supports_minimal && effort == "minimal")
        {
            return Err(ValidationError::new(
                "model does not accept this reasoning effort",
            ));
        }
        config["thinkingConfig"] = json!({"thinkingLevel":effort.to_ascii_uppercase()});
    }
    if let Some(output) = &input.structured_output {
        let mut schema = json!(output.schema);
        transform_keywords(&mut schema, &["format", "maxLength", "minLength"], false)?;
        if !output.description.is_empty() {
            let mut description = output.description.clone();
            if let Some(prior) = schema["description"].as_str().filter(|s| !s.is_empty()) {
                description.push_str("\n\n");
                description.push_str(prior);
            }
            schema["description"] = description.into();
        }
        config["responseMimeType"] = "application/json".into();
        config["responseJsonSchema"] = schema;
    }
    if config.as_object().is_some_and(|o| !o.is_empty()) {
        body["generationConfig"] = config;
    }
    Ok((format!("/models/{model}:generateContent"), body))
}

const ERROR_PATHS: &[&str] = &[
    "/error/status",
    "/error/details/0/reason",
    "/error/details/1/reason",
    "/error/details/2/reason",
    "/0/error/status",
    "/0/error/details/0/reason",
    "/0/error/details/1/reason",
    "/0/error/details/2/reason",
];

/// Read bounded classification tokens from a Google RPC error object or its array-wrapped form.
pub fn error_tokens(body: &[u8]) -> Vec<String> {
    read_error_tokens(body, ERROR_PATHS)
}

fn prompt_reason(reason: &str) -> String {
    if matches!(
        reason,
        "SAFETY" | "OTHER" | "BLOCKLIST" | "PROHIBITED_CONTENT" | "IMAGE_SAFETY"
    ) {
        format!("blockReason:{reason}")
    } else if reason.len() <= 64
        && reason
            .bytes()
            .next()
            .is_some_and(|b| b.is_ascii_uppercase())
        && reason
            .bytes()
            .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit() || b == b'_')
    {
        "blockReason:UNDOCUMENTED".into()
    } else {
        String::new()
    }
}

/// Decode candidate zero, ignoring thought parts and honoring a prompt-level block before any candidate.
pub fn decode_body(body: &[u8]) -> Result<DecodedResponse, DecodeError> {
    let value: Value = serde_json::from_slice(body).map_err(|_| DecodeError::InvalidResponse)?;
    object(&value)?;
    let usage = &value["usageMetadata"];
    object(usage)?;
    let feedback = &value["promptFeedback"];
    object(feedback)?;
    let block = string(&feedback["blockReason"])?;
    let mut reason = String::new();
    let mut text = String::new();
    for (index, candidate) in array(&value["candidates"])?.iter().enumerate() {
        object(candidate)?;
        object(&candidate["content"])?;
        let finish = string(&candidate["finishReason"])?;
        if index == 0 {
            reason = finish.into();
        }
        for part in array(&candidate["content"]["parts"])? {
            object(part)?;
            let contents = string(&part["text"])?;
            let thought = match &part["thought"] {
                Value::Null => false,
                Value::Bool(b) => *b,
                _ => return Err(DecodeError::InvalidResponse),
            };
            if index == 0 && !thought {
                text.push_str(contents);
            }
        }
    }
    if !block.is_empty() && block != "BLOCK_REASON_UNSPECIFIED" {
        reason = prompt_reason(block);
        text.clear();
    }
    let thinking = count(&usage["thoughtsTokenCount"])?;
    let decoded = DecodedResponse {
        text,
        provider_finish_reason: reason,
        served_model: string(&value["modelVersion"])?.into(),
        response_id: string(&value["responseId"])?.into(),
        is_refusal: false,
        usage: Usage {
            input_tokens: count(&usage["promptTokenCount"])?,
            cached_input_tokens: count(&usage["cachedContentTokenCount"])?,
            output_tokens: count(&usage["candidatesTokenCount"])?
                .checked_add(thinking)
                .ok_or(DecodeError::InvalidResponse)?,
            reasoning_tokens: thinking,
            total_tokens: count(&usage["totalTokenCount"])?,
        },
    };
    if !value["error"].is_null() {
        return Err(DecodeError::Reported(error_tokens(body)));
    }
    Ok(decoded)
}

/// Read the last Google RetryInfo delay from an RPC error, capped at one hour.
pub fn retry_delay(body: &[u8]) -> std::time::Duration {
    use std::time::Duration;
    let Ok(envelope) = serde_json::from_slice::<Value>(body) else {
        return Duration::ZERO;
    };
    let object = if envelope.is_array() {
        &envelope[0]
    } else {
        &envelope
    };
    let mut delay = Duration::ZERO;
    if let Some(details) = object["error"]["details"].as_array() {
        for detail in details {
            if !detail.is_object() && !detail.is_null() {
                return Duration::ZERO;
            }
            for field in ["@type", "retryDelay"] {
                if !detail[field].is_null() && !detail[field].is_string() {
                    return Duration::ZERO;
                }
            }
            if detail["@type"] == "type.googleapis.com/google.rpc.RetryInfo" {
                delay = proto_delay(detail["retryDelay"].as_str().unwrap_or_default());
            }
        }
    }
    delay
}
fn proto_delay(value: &str) -> std::time::Duration {
    use std::time::Duration;
    let Some(number) = value.strip_suffix('s') else {
        return Duration::ZERO;
    };
    let (seconds, fraction) = match number.split_once('.') {
        Some((s, f)) if !f.is_empty() && f.len() <= 9 && f.bytes().all(|b| b.is_ascii_digit()) => {
            (s, f)
        }
        Some(_) => return Duration::ZERO,
        None => (number, ""),
    };
    if seconds.is_empty() || seconds.len() > 10 || !seconds.bytes().all(|b| b.is_ascii_digit()) {
        return Duration::ZERO;
    }
    let nanos = fraction.parse::<u32>().unwrap_or(0) * 10_u32.pow(9 - fraction.len() as u32);
    let result = Duration::new(seconds.parse().expect("validated digits"), nanos);
    if result.as_nanos() > i64::MAX as u128 {
        return Duration::ZERO;
    }
    result.min(Duration::from_secs(3600))
}

/// Classify a Google HTTP error or a reported error inside a successful response.
pub fn classify_error(
    status: Option<u16>,
    tokens: &[String],
) -> dex_connectors_sdk::textgen::ErrorOutcome {
    use dex_connectors_sdk::{FailureKind, textgen::ErrorOutcome};
    if status == Some(400) && tokens.iter().any(|s| s == "API_KEY_INVALID") {
        return ErrorOutcome::ProviderRejected(FailureKind::Authentication);
    }
    status.map_or(
        ErrorOutcome::InvalidResponse,
        ErrorOutcome::from_http_status,
    )
}

/// Map a candidate finish reason or prompt block token to the portable finish reason.
/// Unrecognized candidate reasons have no mapping.
pub fn finish_reason(provider_reason: &str) -> Option<&'static str> {
    match provider_reason {
        "STOP" => Some("stop"),
        "MAX_TOKENS" => Some("length"),
        "SAFETY"
        | "RECITATION"
        | "LANGUAGE"
        | "BLOCKLIST"
        | "PROHIBITED_CONTENT"
        | "SPII"
        | "IMAGE_SAFETY"
        | "IMAGE_PROHIBITED_CONTENT"
        | "IMAGE_RECITATION"
        | "IMAGE_OTHER"
        | "ESCALATION"
        | "PUP_LIMITED_DISABLED"
        | "blockReason:SAFETY"
        | "blockReason:OTHER"
        | "blockReason:BLOCKLIST"
        | "blockReason:PROHIBITED_CONTENT"
        | "blockReason:IMAGE_SAFETY"
        | "blockReason:UNDOCUMENTED" => Some("contentPolicy"),
        _ => None,
    }
}
