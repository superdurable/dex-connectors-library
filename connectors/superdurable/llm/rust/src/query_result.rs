// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Translate a decoded provider response into the connector's typed Dex Query branches.

use crate::{chat_provider::ChatProvider, exchange::Protocol, gemini, responses::DecodedResponse};
use dex_connectors_sdk::{
    Failure, FailureKind, QueryAttempt, Receipt,
    providerhttp::is_header_safe_credential,
    textgen::{TextGenerationRequest, TextGenerationResponse},
};

/// Metadata and portable response accumulated during one generateText Query attempt.
pub struct GenerationOutcome {
    receipt: Receipt,
    output: TextGenerationResponse,
}
impl GenerationOutcome {
    /// Start with the resolved model and a receipt whose provider names the effective connection dialect.
    pub fn new(requested_model: &str, receipt: Receipt) -> Self {
        Self {
            receipt,
            output: TextGenerationResponse {
                requested_model: requested_model.into(),
                ..Default::default()
            },
        }
    }

    /// Map an HTTP success to a declared branch, preserving safe identifiers and counts on later failures.
    /// A complete JSON response writes its validated text once; a streamed response already delivered its deltas.
    pub fn complete(
        mut self,
        protocol: Protocol,
        request: &TextGenerationRequest,
        decoded: DecodedResponse,
        credential: &str,
        was_streamed: bool,
        mut write_text: impl FnMut(&str) -> Result<(), crate::responses::DecodeError>,
    ) -> QueryAttempt<TextGenerationResponse> {
        if [&decoded.response_id, &decoded.served_model]
            .iter()
            .any(|value| {
                !value.is_empty()
                    && (value.len() > 256
                        || !is_header_safe_credential(value)
                        || reveals(value, credential))
            })
        {
            return self.invalid("provider returned an invalid model or response identifier");
        }
        self.receipt.provider_object_id = decoded.response_id.clone();
        self.output.response_id = decoded.response_id;
        self.output.served_model = decoded.served_model;
        self.output.usage = match decoded.usage.complete() {
            Ok(usage) => usage,
            Err(error) => return self.invalid(error.message()),
        };
        if reveals(&decoded.provider_finish_reason, credential) {
            return self.invalid("provider returned an invalid finish reason");
        }
        if is_provider_token(&decoded.provider_finish_reason) {
            self.output.provider_finish_reason = decoded.provider_finish_reason;
        }
        let reason = if decoded.is_refusal {
            Some("refusal")
        } else {
            finish_reason(protocol, &self.output.provider_finish_reason)
        };
        let Some(reason) = reason else {
            if self.output.provider_finish_reason.is_empty() {
                return self.invalid("provider returned no recognizable finish reason");
            }
            let message = format!(
                "provider stopped for an unsupported reason: {}",
                self.output.provider_finish_reason
            );
            return self.invalid(&message);
        };
        self.output.finish_reason = reason.into();
        let (branch, text, failure) = match reason {
            "refusal" => {
                return self.reject(
                    "blocked",
                    FailureKind::ProviderRejection,
                    "the model refused the request",
                );
            }
            "contentPolicy" => {
                return self.reject(
                    "blocked",
                    FailureKind::ProviderRejection,
                    "provider stopped the response for a content policy",
                );
            }
            "length" => (
                "truncated",
                decoded.text,
                Some(self.failure(
                    FailureKind::ResponseTooLarge,
                    "provider stopped at the output token limit",
                )),
            ),
            _ => {
                if decoded.text.is_empty() {
                    return self.invalid("provider finished without text");
                }
                let text = match request.extract_structured_answer(&decoded.text) {
                    Ok(text) => text,
                    Err(error) => {
                        return self.invalid(&format!(
                            "structured output does not match its schema {}",
                            error.message()
                        ));
                    }
                };
                ("generated", text.to_owned(), None)
            }
        };
        if reveals(&text, credential) {
            return self.invalid("provider returned credential-bearing text");
        }
        if !was_streamed && !text.is_empty() && write_text(&text).is_err() {
            return QueryAttempt::retry(
                self.failure(
                    FailureKind::Availability,
                    "the text stream could not be written",
                ),
                0.0,
            );
        }
        self.output.text = text;
        QueryAttempt::branch(branch, self.output, self.receipt, failure)
    }

    /// Dispatch one prepared request and turn its transport, response, or provider failure into a Dex Query attempt.
    pub fn execute(
        self,
        exchange: &crate::exchange::GenerationExchange,
        client: &dex_connectors_sdk::providerhttp::ProviderHttpClient,
        request: &TextGenerationRequest,
        credential: &str,
        limits: ResponseLimits,
        writer: impl FnMut(&str) -> Result<(), crate::responses::DecodeError>,
    ) -> QueryAttempt<TextGenerationResponse> {
        match exchange.send(client, credential) {
            Ok(response) => {
                self.read_response(exchange, response, request, credential, limits, writer)
            }
            Err(crate::exchange::ExchangeError::InvalidCredential) => self.reject(
                "defect",
                FailureKind::Authentication,
                "connection credentials are invalid",
            ),
            Err(_) => self.retry(
                FailureKind::Transport,
                "provider request failed before a response was received",
            ),
        }
    }

    /// Consume an HTTP response, applying provider-specific error rules and retry delays before decoding successes.
    pub fn read_response(
        mut self,
        exchange: &crate::exchange::GenerationExchange,
        response: dex_connectors_sdk::providerhttp::ProviderHttpResponse,
        request: &TextGenerationRequest,
        credential: &str,
        limits: ResponseLimits,
        writer: impl FnMut(&str) -> Result<(), crate::responses::DecodeError>,
    ) -> QueryAttempt<TextGenerationResponse> {
        use dex_connectors_sdk::providerhttp::{
            MAX_ERROR_BODY_BYTES, parse_retry_after, read_error_tokens,
        };
        let status = response.status();
        if (200..300).contains(&status) {
            return self.read_success(exchange, response, request, credential, limits, writer);
        }
        self.record_response_headers(exchange.protocol, response.headers(), credential);
        let header_delay = parse_retry_after(
            response.headers().get("Retry-After").unwrap_or_default(),
            std::time::SystemTime::now(),
        );
        // Status still classifies an unreadable error body.
        let body = response
            .read_prefix(MAX_ERROR_BODY_BYTES)
            .unwrap_or_default();
        let tokens = match exchange.protocol {
            Protocol::Gemini => gemini::error_tokens(&body),
            Protocol::Chat(provider) => read_error_tokens(&body, provider.paths()),
            Protocol::ChatGateway => read_error_tokens(&body, ChatProvider::Gateway.paths()),
            Protocol::Responses => read_error_tokens(&body, &["/error/type", "/error/code"]),
            _ => read_error_tokens(&body, &["/error/type", "/error/details/error_code"]),
        };
        let delay = if exchange.protocol == Protocol::Gemini {
            gemini::retry_delay(&body).as_secs_f64()
        } else {
            0.0
        };
        self.provider_error(
            exchange.protocol,
            Some(status),
            tokens,
            credential,
            if delay > 0.0 { delay } else { header_delay },
        )
    }

    /// Consume a successful HTTP exchange, delivering credential-safe text and returning its Dex attempt.
    pub fn read_success(
        mut self,
        exchange: &crate::exchange::GenerationExchange,
        response: dex_connectors_sdk::providerhttp::ProviderHttpResponse,
        request: &TextGenerationRequest,
        credential: &str,
        limits: crate::query_result::ResponseLimits,
        mut writer: impl FnMut(&str) -> Result<(), crate::responses::DecodeError>,
    ) -> QueryAttempt<TextGenerationResponse> {
        use crate::{exchange::ExchangeError, responses::DecodeError};
        use dex_connectors_sdk::providerhttp::{EventStreamError, ProviderHttpError};
        self.record_response_headers(exchange.protocol, response.headers(), credential);
        let was_streamed = exchange.is_event_stream(&response);
        let mut pending = String::new();
        let result =
            exchange.decode_success(response, limits.body_bytes, limits.event_bytes, |part| {
                pending.push_str(part);
                if reveals(&pending, credential) {
                    return Err(DecodeError::InvalidResponse);
                }
                let overlap = credential_overlap(&pending, credential);
                let safe_end = pending.len() - overlap;
                if safe_end > 0 {
                    writer(&pending[..safe_end]).map_err(|_| DecodeError::DeltaWrite)?;
                    pending.drain(..safe_end);
                }
                Ok(())
            });
        match result {
            Ok(decoded) => {
                if !pending.is_empty() && writer(&pending).is_err() {
                    return self.retry(
                        FailureKind::Availability,
                        "the text stream could not be written",
                    );
                }
                self.complete(
                    exchange.protocol,
                    request,
                    decoded,
                    credential,
                    was_streamed,
                    writer,
                )
            }
            Err(ExchangeError::Decode(DecodeError::Reported(tokens))) => {
                self.provider_error(exchange.protocol, None, tokens, credential, 0.0)
            }
            Err(ExchangeError::Decode(DecodeError::DeltaWrite)) => self.retry(
                FailureKind::Availability,
                "the text stream could not be written",
            ),
            Err(
                ExchangeError::Decode(
                    DecodeError::UnexpectedEnd | DecodeError::Stream(EventStreamError::Read(_)),
                )
                | ExchangeError::Http(ProviderHttpError::Transport(_)),
            ) => self.retry(
                FailureKind::Transport,
                "provider response ended before it was complete",
            ),
            Err(
                ExchangeError::Decode(DecodeError::Stream(
                    EventStreamError::StreamTooLarge | EventStreamError::EventTooLarge,
                ))
                | ExchangeError::Http(ProviderHttpError::BodyTooLarge(_)),
            ) => self.reject(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "provider response exceeds the configured size limit",
            ),
            Err(_) => self.invalid("provider response does not match its documented format"),
        }
    }

    fn record_response_headers(
        &mut self,
        protocol: Protocol,
        headers: &dex_connectors_sdk::providerhttp::ResponseHeaders,
        credential: &str,
    ) {
        let request_ids: &[&str] = match protocol {
            Protocol::Claude | Protocol::MessagesGateway => &["request-id"],
            Protocol::Gemini => &["x-goog-request-id", "x-request-id"],
            Protocol::Chat(ChatProvider::DeepSeek) => &["x-ds-trace-id"],
            Protocol::Chat(ChatProvider::Mistral) => &["mistral-correlation-id"],
            _ => &["x-request-id"],
        };
        for name in request_ids {
            let value = headers.get(name).unwrap_or_default().trim();
            if value.len() <= 256 && is_header_safe_credential(value) && !reveals(value, credential)
            {
                self.receipt.provider_request_id = value.to_owned();
                break;
            }
        }
        let rate_limits: &[&str] = match protocol {
            Protocol::Responses => &[
                "x-ratelimit-limit-requests",
                "x-ratelimit-remaining-requests",
                "x-ratelimit-limit-tokens",
                "x-ratelimit-remaining-tokens",
                "x-ratelimit-reset-requests",
                "x-ratelimit-reset-tokens",
            ],
            Protocol::Chat(ChatProvider::Meta) => &[
                "x-ratelimit-limit-requests",
                "x-ratelimit-remaining-requests",
                "x-ratelimit-limit-tokens",
                "x-ratelimit-remaining-tokens",
            ],
            Protocol::Claude | Protocol::MessagesGateway => &[
                "anthropic-ratelimit-requests-limit",
                "anthropic-ratelimit-requests-remaining",
                "anthropic-ratelimit-tokens-limit",
                "anthropic-ratelimit-tokens-remaining",
                "anthropic-ratelimit-input-tokens-limit",
                "anthropic-ratelimit-input-tokens-remaining",
                "anthropic-ratelimit-output-tokens-limit",
                "anthropic-ratelimit-output-tokens-remaining",
            ],
            Protocol::Chat(ChatProvider::Mistral) => &["x-ratelimit-remaining"],
            _ => &[],
        };
        for &name in rate_limits {
            let value = headers.get(name).unwrap_or_default().trim();
            if !value.is_empty()
                && value.len() <= 256
                && value.bytes().all(|b| (b' '..=b'~').contains(&b))
                && !reveals(value, credential)
            {
                self.receipt
                    .metadata
                    .insert(name.to_owned(), value.to_owned());
            }
        }
    }

    fn provider_error(
        self,
        protocol: Protocol,
        status: Option<u16>,
        tokens: Vec<String>,
        credential: &str,
        delay: f64,
    ) -> QueryAttempt<TextGenerationResponse> {
        use dex_connectors_sdk::textgen::ErrorOutcome;
        let safe: Vec<_> = tokens
            .into_iter()
            .filter(|s| is_provider_token(s) && !reveals(s, credential))
            .collect();
        let outcome = match protocol {
            Protocol::Responses => crate::responses::classify_error(status, &safe),
            Protocol::Gemini => crate::gemini::classify_error(status, &safe),
            Protocol::Chat(provider) => provider.classify_error(status, &safe),
            Protocol::ChatGateway => ChatProvider::Gateway.classify_error(status, &safe),
            _ => crate::messages::classify_error(status, &safe),
        };
        let prefix = status.map_or_else(
            || "provider reported an error inside a 2xx response".to_owned(),
            |code| format!("provider returned HTTP {code}"),
        );
        let message = if safe.is_empty() {
            prefix
        } else {
            format!("{prefix} {}", safe.join(" "))
        };
        match outcome {
            ErrorOutcome::InvalidResponse => self.invalid(&message),
            ErrorOutcome::Blocked => {
                let mut state = self;
                state.output.finish_reason = "contentPolicy".into();
                state.reject("blocked", FailureKind::ProviderRejection, &message)
            }
            ErrorOutcome::Retry(kind) => QueryAttempt::retry(self.failure(kind, &message), delay),
            ErrorOutcome::ProviderRejected(kind) => self.reject("providerRejected", kind, &message),
        }
    }

    fn retry(self, kind: FailureKind, message: &str) -> QueryAttempt<TextGenerationResponse> {
        QueryAttempt::retry(self.failure(kind, message), 0.0)
    }

    fn invalid(self, message: &str) -> QueryAttempt<TextGenerationResponse> {
        self.reject("invalidResponse", FailureKind::Protocol, message)
    }
    pub(crate) fn reject(
        self,
        branch: &str,
        kind: FailureKind,
        message: &str,
    ) -> QueryAttempt<TextGenerationResponse> {
        let failure = self.failure(kind, message);
        QueryAttempt::branch(branch, self.output, self.receipt, Some(failure))
    }
    fn failure(&self, kind: FailureKind, message: &str) -> Failure {
        Failure::new(kind, self.receipt.provider.clone(), "generateText", message)
    }
}

fn reveals(value: &str, credential: &str) -> bool {
    !credential.is_empty() && value.contains(credential)
}
pub(crate) fn is_provider_token(value: &str) -> bool {
    !value.is_empty()
        && value.len() <= 64
        && value
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'.' | b'-' | b'_' | b':'))
}

fn finish_reason(protocol: Protocol, token: &str) -> Option<&'static str> {
    match protocol {
        Protocol::Gemini => gemini::finish_reason(token),
        Protocol::Responses => match token {
            "completed" => Some("stop"),
            "max_output_tokens" => Some("length"),
            "content_filter" => Some("contentPolicy"),
            _ => None,
        },
        Protocol::Claude | Protocol::MessagesGateway => match token {
            "end_turn" | "stop_sequence" => Some("stop"),
            "max_tokens" | "model_context_window_exceeded" => Some("length"),
            "refusal" => Some("refusal"),
            _ => None,
        },
        Protocol::Chat(ChatProvider::Mistral) if token == "model_length" => Some("length"),
        Protocol::Chat(ChatProvider::Xai) if token == "end_turn" => Some("stop"),
        _ => match token {
            "stop" => Some("stop"),
            "length" => Some("length"),
            "content_filter" => Some("contentPolicy"),
            _ => None,
        },
    }
}

/// Connection response limits measured in bytes.
#[derive(Clone, Copy)]
pub struct ResponseLimits {
    /// Maximum total body or stream bytes.
    pub body_bytes: usize,
    /// Maximum bytes per server-sent event.
    pub event_bytes: usize,
}

fn credential_overlap(text: &str, credential: &str) -> usize {
    let bytes = text.as_bytes();
    let key = credential.as_bytes();
    let start = bytes.len().saturating_sub(key.len().saturating_sub(1));
    (start..bytes.len())
        .find(|&i| key.starts_with(&bytes[i..]))
        .map_or(0, |i| bytes.len() - i)
}
