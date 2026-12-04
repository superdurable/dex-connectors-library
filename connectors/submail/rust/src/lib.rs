// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Submail SMS credit balances in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Submail service credentials resolved on each request.
#[derive(Clone)]
pub struct Credentials {
    /// Nonsecret SUBMAIL application identifier.
    pub app_id: String,
    /// Private SMS application key.
    pub app_key: SecretString,
}
/// A validated Submail API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    base_url: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call credentials.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Self::bind_project(project, connection_name, None)
    }
    /// Bind the same project credentials with a caller-supplied provider transport.
    pub fn from_project_with_transport(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Arc<dyn ProviderHttpTransport>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Self::bind_project(project, connection_name, Some(transport))
    }
    fn bind_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Option<Arc<dyn ProviderHttpTransport>>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("submail", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Submail connection is missing")?;
        if entry.provider != "submail" {
            return Err("Submail project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(15);
        let mut base_url = String::from("https://api-v4.mysubmail.com");
        let mut limit = 4096;
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" => {
                    let url = value.as_str().ok_or("invalid Submail base URL")?;
                    if !url.is_empty() {
                        base_url = url.to_owned();
                    }
                }
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid Submail timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Submail response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown Submail setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("invalid Submail credential fields".into());
                }
                let field = |name| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .map(str::to_owned)
                        .ok_or("missing Submail credentials")
                };
                Ok(Credentials {
                    app_id: field("appId")?,
                    app_key: SecretString::new(field("appKey")?),
                })
            }),
            None,
        )?;
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, timeout)?,
            None => ProviderHttpClient::new(timeout, AddressPolicy::PublicHttps)?,
        };
        Ok(Self::with_http_client(
            &base_url,
            Arc::new(provider),
            http,
            limit,
        )?)
    }
    /// Bind a private credential source and a bounded HTTP transport. The response limit is in bytes.
    pub fn with_http_client(
        base_url: &str,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new("invalid response size limit"));
        }
        let base_url = sdk::providerhttp::validate_base_url(base_url)?;
        if base_url
            .split_once("://")
            .is_none_or(|(_, host)| host.contains('/'))
        {
            return Err(ValidationError::new("SUBMAIL API URL must be a host root"));
        }
        Ok(Self {
            base_url,
            credentials,
            http,
            max_response_bytes,
        })
    }
    /// Bind the read-only SMS balance query.
    pub fn get_sms_balance(self: &Arc<Self>) -> GetSMSBalanceOperation {
        GetSMSBalanceOperation(self.clone())
    }
}
