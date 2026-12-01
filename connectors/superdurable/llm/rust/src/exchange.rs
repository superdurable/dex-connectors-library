// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Encode and dispatch one text-generation request over the provider HTTP transport.

use crate::{
    chat, encode_responses_request, messages,
    messages_request::{MessagesProvider, encode_messages_request},
    responses::{self, DecodeError, DecodedResponse},
};
use dex_connectors_sdk::{
    ValidationError,
    providerhttp::{
        ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, ProviderHttpResponse,
        is_header_safe_credential, read_bounded_body, validate_base_url,
    },
    textgen::TextGenerationRequest,
};

use crate::chat_provider::ChatProvider;

/// Selects the wire protocol and its supported request settings.
#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Protocol {
    /// OpenAI Responses or a compatible gateway.
    Responses,
    /// Google Gemini generateContent API.
    Gemini,
    /// OpenAI-compatible Chat Completions gateway.
    ChatGateway,
    /// Named Chat Completions provider with model-specific request rules.
    Chat(ChatProvider),
    /// Claude's native Messages API.
    Claude,
    /// Anthropic-compatible Messages gateway.
    MessagesGateway,
}

/// One validated, credential-free request. Each send performs one HTTP POST.
pub struct GenerationExchange {
    pub(crate) protocol: Protocol,
    request: ProviderHttpRequest,
    requests_stream: bool,
}

/// Encode or validate the request before any credentials are resolved.
impl GenerationExchange {
    /// Use the connection's resolved base URL, model, and optional Claude workspace ID.
    pub fn prepare(
        protocol: Protocol,
        base_url: &str,
        connection_model: &str,
        workspace_id: &str,
        input: &TextGenerationRequest,
    ) -> Result<Self, ValidationError> {
        let base = validate_base_url(base_url)?;
        let workspace = validate_workspace(protocol, workspace_id)?;
        let model_path;
        let (path, body) = match protocol {
            Protocol::Gemini => {
                let (path, body) = crate::gemini::encode_request(input, connection_model)?;
                model_path = path;
                (model_path.as_str(), body)
            }
            Protocol::Responses => (
                "/responses",
                encode_responses_request(input, connection_model)?,
            ),
            Protocol::ChatGateway => (
                "/chat/completions",
                chat::encode_request(input, connection_model)?,
            ),
            Protocol::Chat(provider) => (
                if provider == ChatProvider::Meta {
                    "/v1/chat/completions"
                } else {
                    "/chat/completions"
                },
                chat::encode_provider_request(input, connection_model, provider)?,
            ),
            Protocol::Claude | Protocol::MessagesGateway => (
                "/v1/messages",
                encode_messages_request(
                    input,
                    connection_model,
                    if protocol == Protocol::Claude {
                        MessagesProvider::Anthropic
                    } else {
                        MessagesProvider::Compatible
                    },
                )?,
            ),
        };
        let requests_stream = body["stream"].as_bool() == Some(true);
        let mut request = ProviderHttpRequest::new("POST", format!("{base}{path}"))
            .header("Content-Type", "application/json")
            .header(
                "Accept",
                if requests_stream {
                    "text/event-stream"
                } else {
                    "application/json"
                },
            )
            .body(
                serde_json::to_vec(&body)
                    .map_err(|_| ValidationError::new("invalid provider request body"))?,
            );
        if matches!(protocol, Protocol::Claude | Protocol::MessagesGateway) {
            request = request.header("anthropic-version", "2023-06-01");
        }
        if !workspace.is_empty() {
            request = request.header("anthropic-workspace-id", workspace);
        }
        Ok(Self {
            protocol,
            request,
            requests_stream,
        })
    }

    /// Attach a validated credential and send once. The caller inspects the status and headers
    /// before decoding a success or classifying an error; the response owns the connection.
    pub fn send(
        &self,
        client: &ProviderHttpClient,
        credential: &str,
    ) -> Result<ProviderHttpResponse, ExchangeError> {
        if !is_header_safe_credential(credential) {
            return Err(ExchangeError::InvalidCredential);
        }
        let request = if self.protocol == Protocol::Gemini {
            self.request.clone().header("x-goog-api-key", credential)
        } else {
            self.request
                .clone()
                .header("Authorization", format!("Bearer {credential}"))
        };
        client.send_traced(&request).map_err(ExchangeError::Http)
    }

    pub(crate) fn is_event_stream(&self, response: &ProviderHttpResponse) -> bool {
        self.requests_stream
            && response
                .headers()
                .get("Content-Type")
                .and_then(|s| s.trim().parse::<mime::Mime>().ok())
                .is_some_and(|media| {
                    media
                        .essence_str()
                        .eq_ignore_ascii_case("text/event-stream")
                })
    }

    /// Decode a successful response with bounded reads. A gateway may return JSON to a streaming request.
    /// The response is released on completion, including when the delta writer fails.
    pub fn decode_success(
        &self,
        mut response: ProviderHttpResponse,
        maximum_bytes: usize,
        maximum_event_bytes: usize,
        write_delta: impl FnMut(&str) -> Result<(), DecodeError>,
    ) -> Result<DecodedResponse, ExchangeError> {
        if !(200..300).contains(&response.status()) {
            return Err(ExchangeError::Decode(DecodeError::InvalidResponse));
        }
        let stream = self.is_event_stream(&response);
        let mut decoded = if stream {
            let mut events = response.events(maximum_bytes, maximum_event_bytes);
            match self.protocol {
                Protocol::Gemini => Err(DecodeError::InvalidResponse),
                Protocol::Responses => responses::decode_stream(&mut events, write_delta),
                Protocol::Chat(provider) => {
                    chat::decode_stream(&mut events, write_delta, provider.paths())
                }
                Protocol::ChatGateway => {
                    chat::decode_stream(&mut events, write_delta, &["/error/type", "/error/code"])
                }
                Protocol::Claude | Protocol::MessagesGateway => {
                    messages::decode_stream(&mut events, write_delta)
                }
            }
        } else {
            let bytes =
                read_bounded_body(&mut response, maximum_bytes).map_err(ExchangeError::Http)?;
            match self.protocol {
                Protocol::Gemini => crate::gemini::decode_body(&bytes),
                Protocol::Responses => responses::decode_body(&bytes),
                Protocol::Chat(provider) => chat::decode_body(&bytes, provider.paths()),
                Protocol::ChatGateway => chat::decode_body(&bytes, &["/error/type", "/error/code"]),
                Protocol::Claude | Protocol::MessagesGateway => messages::decode_body(&bytes),
            }
        }
        .map_err(ExchangeError::Decode)?;
        if self.protocol == Protocol::Chat(ChatProvider::Xai) {
            let usage = &mut decoded.usage;
            let already_counted = usage.total_tokens > 0
                && usage.total_tokens.checked_sub(usage.input_tokens) == Some(usage.output_tokens);
            if usage.reasoning_tokens > 0
                && usage.output_tokens >= 0
                && !already_counted
                && let Some(total) = usage.output_tokens.checked_add(usage.reasoning_tokens)
            {
                usage.output_tokens = total;
            }
        }
        Ok(decoded)
    }
}

/// Typed failure of a provider exchange, without request or response text.
#[derive(Debug)]
pub enum ExchangeError {
    /// A credential was empty or unsafe for an HTTP header; nothing was sent.
    InvalidCredential,
    /// Transport, address policy, or bounded response read failure.
    Http(ProviderHttpError),
    /// Malformed payload, interrupted stream, or provider-reported error.
    Decode(DecodeError),
}

impl std::fmt::Display for ExchangeError {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::InvalidCredential => formatter.write_str("invalid provider credential"),
            Self::Http(error) => error.fmt(formatter),
            Self::Decode(error) => error.fmt(formatter),
        }
    }
}
impl std::error::Error for ExchangeError {}

pub(crate) fn validate_workspace(
    protocol: Protocol,
    workspace_id: &str,
) -> Result<&str, ValidationError> {
    let workspace = workspace_id.trim();
    if !workspace.is_empty()
        && !(protocol == Protocol::Claude
            && workspace.strip_prefix("wrkspc_").is_some_and(|id| {
                (1..=128).contains(&id.len()) && id.bytes().all(|byte| byte.is_ascii_alphanumeric())
            }))
    {
        return Err(ValidationError::new(
            "invalid Anthropic workspace ID for this connection",
        ));
    }
    Ok(workspace)
}
