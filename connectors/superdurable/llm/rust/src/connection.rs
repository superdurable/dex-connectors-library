// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! One generation connection resolved from its manifest configuration.
use crate::{
    exchange::{GenerationExchange, Protocol, validate_workspace},
    gateway::Gateway,
    named_provider::NamedProvider,
    query_result::{GenerationOutcome, ResponseLimits},
    responses::DecodeError,
};
use dex_connectors_sdk::{
    FailureKind, QueryAttempt, Receipt, ValidationError,
    providerhttp::{AddressPolicy, ProviderHttpClient},
    textgen::{ModelIdRule, TextGenerationRequest, TextGenerationResponse},
};
use serde::Deserialize;
use serde_json::Value;

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase", deny_unknown_fields)]
struct Config {
    provider: String,
    base_url: String,
    model: String,
    region: String,
    anthropic_workspace_id: String,
    max_response_bytes: i64,
    openai_compatible_api: String,
    models: Vec<String>,
    model_context_window_tokens: Vec<String>,
}

/// A reusable, credential-free client. Each invocation receives the current key.
pub struct GenerationConnection {
    provider: String,
    protocol: Protocol,
    base_url: String,
    model: String,
    workspace: String,
    max_bytes: usize,
    http: ProviderHttpClient,
}

impl GenerationConnection {
    /// Load the connector's configuration object, validate its fields, and construct the transport without contacting the provider.
    pub fn from_configuration(value: Value) -> Result<Self, ValidationError> {
        Self::from_configuration_and_optional_client(value, None)
    }

    /// Load and validate the configuration like [`Self::from_configuration`], but send every
    /// provider request through `http` instead of a client built from the configuration.
    ///
    /// Use it with [`ProviderHttpClient::with_transport`] to replay recorded provider
    /// exchanges; `http` keeps its own request timeout and address policy.
    ///
    /// # Errors
    ///
    /// Returns [`ValidationError`] for an invalid configuration field.
    pub fn from_configuration_with_http_client(
        value: Value,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        Self::from_configuration_and_optional_client(value, Some(http))
    }

    fn from_configuration_and_optional_client(
        value: Value,
        supplied_http: Option<ProviderHttpClient>,
    ) -> Result<Self, ValidationError> {
        let config: Config = serde_json::from_value(value)
            .map_err(|_| ValidationError::new("invalid LLM connection configuration field"))?;
        let custom = matches!(
            config.provider.as_str(),
            "openai-compatible" | "anthropic-compatible"
        );
        let (protocol, base_url, model, max_bytes, http) = if custom {
            if !matches!(config.region.as_str(), "" | "global") {
                return Err(ValidationError::new("gateway requires the global region"));
            }
            let gateway = Gateway::resolve(
                &config.provider,
                &config.base_url,
                &config.model,
                &config.openai_compatible_api,
                &config.models,
                &config.model_context_window_tokens,
            )?;
            let max_bytes = if config.max_response_bytes == 0 {
                8 << 20
            } else {
                usize::try_from(config.max_response_bytes)
                    .map_err(|_| ValidationError::new("invalid maximum response size"))?
            };
            let http = match supplied_http {
                Some(http) => http,
                None => gateway.http_client()?,
            };
            (
                gateway.protocol,
                gateway.base_url,
                gateway.model,
                max_bytes,
                http,
            )
        } else {
            if !config.base_url.is_empty()
                || !matches!(
                    config.openai_compatible_api.as_str(),
                    "" | "chat-completions"
                )
            {
                return Err(ValidationError::new(
                    "custom endpoint settings require a compatible gateway",
                ));
            }
            let named = NamedProvider::resolve_with_model_list(
                &config.provider,
                &config.region,
                &config.model,
                config.max_response_bytes,
                &config.models,
                &config.model_context_window_tokens,
            )?;
            (
                named.protocol,
                named.base_url.to_owned(),
                named.model,
                named.max_response_bytes,
                match supplied_http {
                    Some(http) => http,
                    None => {
                        ProviderHttpClient::new(named.request_timeout, AddressPolicy::PublicHttps)?
                    }
                },
            )
        };
        let workspace = validate_workspace(protocol, &config.anthropic_workspace_id)?.to_owned();
        Ok(Self {
            provider: config.provider,
            protocol,
            base_url,
            model,
            workspace,
            max_bytes,
            http,
        })
    }

    /// Generate text with the current credential and stream writer. Local validation selects defect before dispatch.
    pub fn generate_text(
        &self,
        request: &TextGenerationRequest,
        credential: &str,
        receipt: Receipt,
        writer: impl FnMut(&str) -> Result<(), DecodeError>,
    ) -> QueryAttempt<TextGenerationResponse> {
        self.invoke_with_credential(
            request,
            receipt,
            || Ok(dex_connectors_sdk::SecretString::new(credential)),
            writer,
        )
    }

    pub(crate) fn provider(&self) -> &str {
        &self.provider
    }

    pub(crate) fn invoke_with_credential(
        &self,
        request: &TextGenerationRequest,
        mut receipt: Receipt,
        resolve: impl FnOnce() -> Result<
            dex_connectors_sdk::SecretString,
            dex_connectors_sdk::CredentialError,
        >,
        writer: impl FnMut(&str) -> Result<(), DecodeError>,
    ) -> QueryAttempt<TextGenerationResponse> {
        receipt.provider = self.provider.clone();
        let rule = if self.protocol == Protocol::Gemini {
            ModelIdRule::PathSegment
        } else {
            ModelIdRule::Body
        };
        let selected = match rule.resolve(&request.model, &self.model) {
            Ok(model) => model,
            Err(error) => {
                return GenerationOutcome::new("", receipt).reject(
                    "defect",
                    FailureKind::Validation,
                    error.message(),
                );
            }
        };
        let outcome = GenerationOutcome::new(&selected, receipt);
        let exchange = match GenerationExchange::prepare(
            self.protocol,
            &self.base_url,
            &selected,
            &self.workspace,
            request,
        ) {
            Ok(exchange) => exchange,
            Err(error) => {
                return outcome.reject("defect", FailureKind::Validation, error.message());
            }
        };
        let credential = match resolve() {
            Ok(key) => key,
            Err(_) => {
                return outcome.reject(
                    "defect",
                    FailureKind::Authentication,
                    "connection credentials are unavailable",
                );
            }
        };
        outcome.execute(
            &exchange,
            &self.http,
            request,
            credential.reveal(),
            ResponseLimits {
                body_bytes: self.max_bytes,
                event_bytes: 1 << 20,
            },
            writer,
        )
    }
}
