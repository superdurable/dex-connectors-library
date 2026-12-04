// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read TiankeChat knowledge entry metadata in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod knowledge_page;
mod models;
mod operations;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// App ID and App Secret resolved together for each provider call.
#[derive(Clone)]
pub struct Credentials {
    /// App ID assigned by TiankeChat.
    pub app_id: String,
    /// Secret used to sign requests for this application.
    pub app_secret: SecretString,
}

/// A validated TiankeChat API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    max_response_bytes: usize,
    base_url: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("tiankechat", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("TiankeChat connection is missing")?;
        if entry.provider != "tiankechat" {
            return Err("TiankeChat project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(10);
        let mut limit = 2097152;
        let mut base_url = String::from("https://chat.open-code.cn");
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    base_url = value
                        .as_str()
                        .ok_or("invalid TiankeChat base URL")?
                        .to_owned();
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid TiankeChat timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid TiankeChat response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown TiankeChat setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("invalid credential fields".into());
                }
                Ok(Credentials {
                    app_id: fields
                        .get("app_id")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("missing App ID")?
                        .to_owned(),
                    app_secret: SecretString::new(
                        fields
                            .get("app_secret")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing app secret")?,
                    ),
                })
            }),
            None,
        )?;
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, timeout)?,
            None => ProviderHttpClient::new(
                timeout,
                if base_url.to_ascii_lowercase().starts_with("http://") {
                    AddressPolicy::PrivateNetworkHttp
                } else {
                    AddressPolicy::PublicHttps
                },
            )?,
        };
        Ok(Self::with_http_client(
            Arc::new(provider),
            http,
            limit,
            &base_url,
        )?)
    }
    /// Bind a private credential source and a bounded HTTP transport. The response limit is in bytes.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new("invalid response size limit"));
        }
        let origin = sdk::providerhttp::validate_base_url(base_url)?
            .trim_end_matches('/')
            .to_owned();
        if origin
            .split_once("://")
            .is_none_or(|(_, authority)| authority.contains('/'))
        {
            return Err(ValidationError::new("TiankeChat requires a base origin"));
        }
        Ok(Self {
            credentials,
            http,
            base_url: origin,
            max_response_bytes,
        })
    }
    /// Bind the read-only knowledge entry metadata operation.
    pub fn list_knowledge_entries(self: &Arc<Self>) -> ListKnowledgeEntriesOperation {
        ListKnowledgeEntriesOperation::with_signing_sources(
            self.clone(),
            std::time::SystemTime::now,
            || {
                let mut nonce = [0u8; 16];
                getrandom::fill(&mut nonce).ok()?;
                Some(nonce)
            },
        )
    }
}
