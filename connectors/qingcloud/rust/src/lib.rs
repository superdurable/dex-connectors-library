// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read QingCloud zone list in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod zone_response;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

const PRODUCTION: &str = "https://api.qingcloud.com";

/// Private provider credentials resolved for each query attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Public access key ID stored in the connection.
    pub access_key_id: String,
    /// Private signing key paired with the public key.
    pub secret_access_key: SecretString,
}

/// A validated QingCloud API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("qingcloud", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("QingCloud connection is missing")?;
        if entry.provider != "qingcloud" {
            return Err("QingCloud project connection provider differs".into());
        }
        let mut origin = PRODUCTION.to_owned();
        let mut timeout = Duration::from_secs(15);
        let mut limit = 65536;
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" | "baseUrl" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    origin = sdk::providerhttp::validate_base_url(
                        value.as_str().ok_or("invalid QingCloud URL")?,
                    )?;
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid QingCloud timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid QingCloud response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown QingCloud setting".into()),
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
                    access_key_id: String::from(
                        fields
                            .get("accessKeyId")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing credential field")?,
                    ),
                    secret_access_key: SecretString::new(
                        fields
                            .get("secretAccessKey")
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
        if origin
            .split_once("://")
            .is_none_or(|(_, host)| host.contains('/'))
        {
            return Err(ValidationError::new(
                "QingCloud API URL must be a host root",
            ));
        }
        Ok(Self {
            origin: origin.to_owned(),
            credentials,
            http,
            max_response_bytes,
        })
    }
    /// Bind the read-only zone list operation.
    pub fn describe_zones(self: &Arc<Self>) -> DescribeZonesOperation {
        DescribeZonesOperation::new(self.clone())
    }
}
