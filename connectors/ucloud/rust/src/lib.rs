// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read UCloud region list in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod region_response;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

const PRODUCTION: &str = "https://api.ucloud.cn";

/// Private provider credentials resolved for each query attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Public access key ID stored in the connection.
    pub public_key: SecretString,
    /// Private signing key paired with the public key.
    pub private_key: SecretString,
}

/// A validated UCloud API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    origin: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("ucloud", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("UCloud connection is missing")?;
        if entry.provider != "ucloud" {
            return Err("UCloud project connection provider differs".into());
        }
        let mut origin = PRODUCTION.to_owned();
        let mut timeout = Duration::from_secs(10);
        let mut limit = 262144;
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" | "baseUrl" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    origin = sdk::providerhttp::validate_base_url(
                        value.as_str().ok_or("invalid UCloud URL")?,
                    )?;
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid UCloud timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid UCloud response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown UCloud setting".into()),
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
                    public_key: SecretString::new(
                        fields
                            .get("public_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing credential field")?,
                    ),
                    private_key: SecretString::new(
                        fields
                            .get("private_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing credential field")?,
                    ),
                })
            }),
            None,
        )?;
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, timeout)?,
            None => ProviderHttpClient::new(
                timeout,
                if origin.starts_with("http://") {
                    AddressPolicy::PrivateNetworkHttp
                } else {
                    AddressPolicy::PublicHttps
                },
            )?,
        };
        Self::bind(&origin, Arc::new(provider), http, limit).map_err(Into::into)
    }
    /// Bind a private credential source and a bounded HTTP transport. The response limit is in bytes.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        Self::bind(PRODUCTION, credentials, http, max_response_bytes)
    }
    fn bind(
        origin: &str,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 {
            return Err(ValidationError::new("invalid response size limit"));
        }
        Ok(Self {
            origin: if origin
                .split_once("://")
                .is_some_and(|(_, host)| !host.contains('/'))
            {
                format!("{origin}/")
            } else {
                origin.to_owned()
            },
            credentials,
            http,
            max_response_bytes,
        })
    }
    /// Bind the read-only region list operation.
    pub fn get_region(self: &Arc<Self>) -> GetRegionOperation {
        GetRegionOperation::new(self.clone())
    }
}
