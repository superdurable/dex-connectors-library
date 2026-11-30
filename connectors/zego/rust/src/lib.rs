// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Zego room member count in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod room_response;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// App ID and ServerSecret resolved together for each provider call.
#[derive(Clone)]
pub struct Credentials {
    /// App ID assigned by Zego.
    pub app_id: String,
    /// Secret used to sign requests for this application.
    pub server_secret: SecretString,
}

/// A validated Zego API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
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
        let key = sdk::projectconfig::ConnectionKey::new("zego", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Zego connection is missing")?;
        if entry.provider != "zego" {
            return Err("Zego project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(10);
        let mut limit = 1 << 20;
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid Zego timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Zego response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown Zego setting".into()),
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
                        .get("appId")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("missing App ID")?
                        .to_owned(),
                    server_secret: SecretString::new(
                        fields
                            .get("serverSecret")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing app secret")?,
                    ),
                })
            }),
            None,
        )?;
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, timeout)?,
            None => ProviderHttpClient::new(timeout, AddressPolicy::PublicHttps)?,
        };
        Ok(Self::with_http_client(Arc::new(provider), http, limit)?)
    }
    /// Bind a private credential source and a bounded HTTP transport. The response limit is in bytes.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes > 16 << 20 {
            return Err(ValidationError::new("invalid response size limit"));
        }
        Ok(Self {
            credentials,
            http,
            max_response_bytes: if max_response_bytes == 0 {
                1 << 20
            } else {
                max_response_bytes
            },
        })
    }
    /// Bind the read-only room member count operation.
    pub fn get_room_user_count(self: &Arc<Self>) -> GetRoomUserCountOperation {
        GetRoomUserCountOperation::with_signing_sources(
            self.clone(),
            std::time::SystemTime::now,
            || {
                let mut nonce = [0u8; 8];
                getrandom::fill(&mut nonce).ok()?;
                Some(nonce)
            },
        )
    }
}
