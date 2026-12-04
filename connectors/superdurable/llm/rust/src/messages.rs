// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Decoding for Claude and compatible Messages providers.

use crate::responses::{DecodeError, DecodedResponse};
use dex_connectors_sdk::{
    FailureKind,
    providerhttp::{ServerSentEventReader, read_error_tokens},
    textgen::{ErrorOutcome, Usage},
};
use serde::Deserialize;
use serde_json::Value;
use std::{collections::HashMap, io::Read};

#[derive(Default, Deserialize)]
struct TokenCounts {
    input_tokens: Option<i64>,
    cache_creation_input_tokens: Option<i64>,
    cache_read_input_tokens: Option<i64>,
    output_tokens: Option<i64>,
    output_tokens_details: Option<OutputDetails>,
}

#[derive(Deserialize)]
struct OutputDetails {
    thinking_tokens: Option<i64>,
}

impl TokenCounts {
    fn merge(&mut self, update: Self) {
        self.input_tokens = update.input_tokens.or(self.input_tokens);
        self.cache_creation_input_tokens = update
            .cache_creation_input_tokens
            .or(self.cache_creation_input_tokens);
        self.cache_read_input_tokens = update
            .cache_read_input_tokens
            .or(self.cache_read_input_tokens);
        self.output_tokens = update.output_tokens.or(self.output_tokens);
        if update
            .output_tokens_details
            .as_ref()
            .is_some_and(|d| d.thinking_tokens.is_some())
        {
            self.output_tokens_details = update.output_tokens_details;
        }
    }

    fn finish(self) -> Result<Usage, DecodeError> {
        let cached = self.cache_read_input_tokens.unwrap_or_default();
        let output = self.output_tokens.unwrap_or_default();
        let reasoning = self
            .output_tokens_details
            .and_then(|d| d.thinking_tokens)
            .unwrap_or_default();
        let input = [
            self.input_tokens.unwrap_or_default(),
            self.cache_creation_input_tokens.unwrap_or_default(),
            cached,
        ]
        .into_iter()
        .try_fold(0_i64, |sum, count| {
            (count >= 0).then(|| sum.checked_add(count)).flatten()
        })
        .ok_or(DecodeError::InvalidResponse)?;
        if output < 0 || reasoning < 0 {
            return Err(DecodeError::InvalidResponse);
        }
        Ok(Usage {
            input_tokens: input,
            cached_input_tokens: cached,
            output_tokens: output,
            reasoning_tokens: reasoning,
            total_tokens: input
                .checked_add(output)
                .ok_or(DecodeError::InvalidResponse)?,
        })
    }
}

#[derive(Default, Deserialize)]
struct Message {
    #[serde(rename = "type")]
    kind: Option<String>,
    id: Option<String>,
    model: Option<String>,
    content: Option<Vec<Block>>,
    usage: Option<TokenCounts>,
    stop_reason: Option<String>,
}

#[derive(Deserialize)]
struct Block {
    #[serde(rename = "type")]
    kind: Option<String>,
    text: Option<String>,
    #[serde(rename = "thinking")]
    _thinking: Option<String>,
}

#[derive(Deserialize)]
struct Event {
    #[serde(rename = "type")]
    kind: Option<String>,
    message: Option<Message>,
    index: Option<i64>,
    content_block: Option<Block>,
    delta: Option<Value>,
    usage: Option<TokenCounts>,
}

fn reported(body: &[u8]) -> DecodeError {
    DecodeError::Reported(read_error_tokens(
        body,
        &["/error/type", "/error/details/error_code"],
    ))
}

impl Message {
    fn finish(self, text: String) -> Result<DecodedResponse, DecodeError> {
        let reason = self.stop_reason.unwrap_or_default();
        Ok(DecodedResponse {
            text,
            response_id: self.id.unwrap_or_default(),
            served_model: self.model.unwrap_or_default(),
            is_refusal: reason == "refusal",
            provider_finish_reason: reason,
            usage: self.usage.unwrap_or_default().finish()?,
        })
    }
}

/// Decode an entire Messages response, retaining only visible text.
pub fn decode_body(body: &[u8]) -> Result<DecodedResponse, DecodeError> {
    let mut message: Message =
        serde_json::from_slice(body).map_err(|_| DecodeError::InvalidResponse)?;
    match message.kind.as_deref() {
        Some("error") => Err(reported(body)),
        Some("message") => {
            let text = message
                .content
                .take()
                .unwrap_or_default()
                .into_iter()
                .filter(|b| b.kind.as_deref() == Some("text"))
                .filter_map(|b| b.text)
                .collect();
            message.finish(text)
        }
        _ => Err(DecodeError::InvalidResponse),
    }
}

/// Read indexed content blocks through message_stop and forward visible text immediately.
pub fn decode_stream<R: Read>(
    reader: &mut ServerSentEventReader<R>,
    mut write_delta: impl FnMut(&str) -> Result<(), DecodeError>,
) -> Result<DecodedResponse, DecodeError> {
    let mut started: Option<Message> = None;
    let mut blocks = HashMap::new();
    let mut text = String::new();
    while let Some(event) = reader.read_event().map_err(DecodeError::Stream)? {
        let data = event.data.as_bytes();
        let envelope: Event =
            serde_json::from_slice(data).map_err(|_| DecodeError::InvalidResponse)?;
        let kind = envelope.kind.as_deref().unwrap_or_default();
        if event.event_type == "error" || kind == "error" {
            return Err(reported(data));
        }
        if kind == "message_start" {
            let mut message = envelope.message.ok_or(DecodeError::InvalidResponse)?;
            if started.is_some() {
                return Err(DecodeError::InvalidResponse);
            }
            message.content = None;
            message.stop_reason = None;
            started = Some(message);
            continue;
        }
        if !matches!(
            kind,
            "content_block_start"
                | "content_block_delta"
                | "content_block_stop"
                | "message_delta"
                | "message_stop"
        ) {
            continue;
        }
        let message = started.as_mut().ok_or(DecodeError::InvalidResponse)?;
        let visible = match kind {
            "message_stop" => {
                return started
                    .take()
                    .ok_or(DecodeError::InvalidResponse)?
                    .finish(text);
            }
            "content_block_start" => {
                let block = envelope.content_block.ok_or(DecodeError::InvalidResponse)?;
                let is_text = block.kind.as_deref() == Some("text");
                blocks.insert(
                    envelope.index.ok_or(DecodeError::InvalidResponse)?,
                    block.kind.unwrap_or_default(),
                );
                block.text.filter(|_| is_text)
            }
            "content_block_delta" => {
                let delta: Block =
                    serde_json::from_value(envelope.delta.ok_or(DecodeError::InvalidResponse)?)
                        .map_err(|_| DecodeError::InvalidResponse)?;
                let expected = match delta.kind.as_deref() {
                    Some("text_delta") => "text",
                    Some("thinking_delta") => "thinking",
                    _ => continue,
                };
                if envelope
                    .index
                    .and_then(|i| blocks.get(&i))
                    .map(String::as_str)
                    != Some(expected)
                {
                    return Err(DecodeError::InvalidResponse);
                }
                delta.text.filter(|_| expected == "text")
            }
            "message_delta" => {
                #[derive(Deserialize)]
                struct Stop {
                    stop_reason: Option<String>,
                }
                let delta: Stop =
                    serde_json::from_value(envelope.delta.ok_or(DecodeError::InvalidResponse)?)
                        .map_err(|_| DecodeError::InvalidResponse)?;
                if let Some(reason) = delta.stop_reason.filter(|s| !s.is_empty()) {
                    message.stop_reason = Some(reason);
                }
                if let Some(update) = envelope.usage {
                    message
                        .usage
                        .get_or_insert_with(Default::default)
                        .merge(update);
                }
                None
            }
            _ => None,
        };
        if let Some(part) = visible.filter(|s| !s.is_empty()) {
            write_delta(&part)?;
            text.push_str(&part);
        }
    }
    Err(DecodeError::UnexpectedEnd)
}

/// Classify a Messages HTTP or stream error using sanitized provider tokens.
pub fn classify_error(status: Option<u16>, tokens: &[String]) -> ErrorOutcome {
    let has = |token: &str| tokens.iter().any(|s| s == token);
    if has("enforced_spend_limit_reached") || has("billing_error") {
        return ErrorOutcome::ProviderRejected(FailureKind::QuotaExhausted);
    }
    if status == Some(501) {
        return ErrorOutcome::ProviderRejected(FailureKind::ProviderRejection);
    }
    if ["overloaded_error", "api_error", "timeout_error"]
        .into_iter()
        .any(has)
    {
        return ErrorOutcome::Retry(FailureKind::Availability);
    }
    if has("rate_limit_error") {
        return ErrorOutcome::Retry(FailureKind::RateLimit);
    }
    status.map_or(
        ErrorOutcome::InvalidResponse,
        ErrorOutcome::from_http_status,
    )
}
