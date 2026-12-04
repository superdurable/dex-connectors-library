// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Standard Webhooks delivery for Dex Flows.
mod config;
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
#[rustfmt::skip]
mod generated_trigger_bindings;
pub use generated_trigger_bindings::{
    RequestReceivedTrigger, define_request_received_trigger_binding,
};
mod request_runner;
pub use request_runner::new_project_request_received_endpoint_runner;
mod request_event;
mod request_verification;
pub use request_event::{
    RequestReceivedTriggerConfiguration, WebhookRequestEvent, new_request_decoder,
};
mod send_event;
pub use config::Config;
pub use credentials::Credentials;
use dex_connectors_sdk::{
    CredentialProvider, ValidationError, projectconfig,
    providerhttp::{AddressPolicy, ProviderHttpClient},
};
pub use request_verification::new_request_verifier;
pub use send_event::*;
use std::{
    sync::Arc,
    time::{Duration, SystemTime},
};

/// An HTTPS receiver and per-call signing credentials. Construction performs no network I/O.
pub struct Client {
    config: Config,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}
impl Client {
    /// Bind a webhook connection from Dex Web and resolve its key for each attempt.
    pub fn from_project(
        project: &projectconfig::LoadedProject,
        name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = projectconfig::ConnectionKey::new("webhook", name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Missing webhook connection")?;
        if entry.provider != "webhook" {
            return Err("Webhook connection provider differs".into());
        }
        let config = serde_json::from_value(serde_json::Value::Object(
            entry.configuration.to_json_object()?.into_iter().collect(),
        ))?;
        let credentials = projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(credentials::decode),
            None,
        )?;
        Self::new(config, Arc::new(credentials)).map_err(Into::into)
    }
    /// Construct a webhook client with a redirect-safe HTTPS transport and a 25-second timeout.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        Self::with_http_client(
            config,
            credentials,
            ProviderHttpClient::new(Duration::from_secs(25), AddressPolicy::PrivateNetworkHttp)?,
            Arc::new(SystemTime::now),
        )
    }
    /// Bind an explicit transport and clock for signing and receipt timestamps.
    pub fn with_http_client(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    ) -> Result<Self, ValidationError> {
        config.apply_defaults_and_validate()?;
        Ok(Self {
            config,
            credentials,
            http,
            clock,
        })
    }
    /// Bind the signed event Mutation to this connection.
    pub fn send_event(self: &Arc<Self>) -> SendEventOperation {
        SendEventOperation(self.clone())
    }
}

fn deserialize_present_json<'de, D: serde::Deserializer<'de>>(
    source: D,
) -> Result<Option<Box<serde_json::value::RawValue>>, D::Error> {
    <Box<serde_json::value::RawValue> as serde::Deserialize>::deserialize(source).map(Some)
}
