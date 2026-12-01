// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Connection settings for self-hosted or public compatible generation APIs.
use crate::{
    exchange::{GenerationExchange, Protocol},
    named_provider::validate_model_list,
};
use dex_connectors_sdk::{
    ValidationError,
    providerhttp::{AddressPolicy, ProviderHttpClient, address_refusal_reason, validate_base_url},
    textgen::{ModelIdRule, TextGenerationRequest},
};
use std::{net::IpAddr, time::Duration};
use url::{Host, Url};

/// Validated connection to an OpenAI-compatible or Anthropic-compatible API root.
pub struct Gateway {
    pub(crate) protocol: Protocol,
    pub(crate) base_url: String,
    pub(crate) model: String,
    address_policy: AddressPolicy,
}

impl Gateway {
    /// Validate the gateway root and model picker without DNS or provider calls.
    /// OpenAI defaults to Chat Completions. Anthropic accepts a root preceding /v1/messages.
    pub fn resolve(
        provider: &str,
        base_url: &str,
        model: &str,
        api: &str,
        models: &[String],
        windows: &[String],
    ) -> Result<Self, ValidationError> {
        let protocol = match (provider, api) {
            ("openai-compatible", "" | "chat-completions") => Protocol::ChatGateway,
            ("openai-compatible", "responses") => Protocol::Responses,
            ("anthropic-compatible", "" | "chat-completions") => Protocol::MessagesGateway,
            _ => {
                return Err(ValidationError::new(
                    "unsupported gateway provider or protocol",
                ));
            }
        };
        let model = ModelIdRule::Body.resolve(model, "")?;
        validate_model_list(ModelIdRule::Body, &model, models, windows)?;
        let base_url = validate_base_url(base_url.trim())?;
        let invalid = || ValidationError::new("invalid gateway base URL");
        if base_url.contains('\\') {
            return Err(invalid());
        }
        let parsed = Url::parse(&base_url).map_err(|_| invalid())?;
        let path = parsed.path().trim_end_matches('/');
        if protocol == Protocol::MessagesGateway {
            if path.ends_with("/messages") || path.ends_with("/v1") {
                return Err(ValidationError::new(
                    "Messages gateway root must precede /v1/messages",
                ));
            }
        } else if !path.ends_with("/v1") {
            return Err(ValidationError::new("OpenAI gateway root must end in /v1"));
        }
        let host = parsed.host().ok_or_else(invalid)?;
        let literal = match host {
            Host::Ipv4(v) => Some(IpAddr::V4(v)),
            Host::Ipv6(v) => Some(IpAddr::V6(v).to_canonical()),
            _ => None,
        };
        let is_loopback =
            host == Host::Domain("localhost") || literal.is_some_and(|ip| ip.is_loopback());
        let address_policy = if is_loopback {
            AddressPolicy::LoopbackOnly
        } else {
            AddressPolicy::PublicHttps
        };
        if literal
            .is_some_and(|ip| address_refusal_reason(ip, parsed.scheme(), address_policy).is_some())
        {
            return Err(ValidationError::new(
                "gateway host must be public or loopback",
            ));
        }
        Ok(Self {
            protocol,
            base_url,
            model,
            address_policy,
        })
    }

    /// Create a redirect-free transport that checks each resolved address before dialing.
    pub fn http_client(&self) -> Result<ProviderHttpClient, ValidationError> {
        ProviderHttpClient::new(Duration::from_secs(870), self.address_policy)
    }

    /// Encode one portable request for this gateway using its configured model as the fallback.
    pub fn prepare(
        &self,
        input: &TextGenerationRequest,
    ) -> Result<GenerationExchange, ValidationError> {
        GenerationExchange::prepare(self.protocol, &self.base_url, &self.model, "", input)
    }
}
