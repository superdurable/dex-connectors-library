// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Qiniu bucket list in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private provider credentials resolved for each query attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Private access key from the named connection.
    pub access_key: SecretString,
    /// Private signing key from the named connection.
    pub secret_key: SecretString,
}

/// A validated Qiniu API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    buckets_url: String,
    signing_target: String,
    signing_host: String,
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
        let key = sdk::projectconfig::ConnectionKey::new("qiniu", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Qiniu connection is missing")?;
        if entry.provider != "qiniu" {
            return Err("Qiniu project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(10);
        let mut limit = 262144;
        let mut base_url = String::new();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => base_url = value.as_str().ok_or("invalid Qiniu endpoint")?.to_owned(),
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid Qiniu timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Qiniu response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown Qiniu setting".into()),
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
                    access_key: SecretString::new(
                        fields
                            .get("access_key")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing access key")?,
                    ),
                    secret_key: SecretString::new(
                        fields
                            .get("secret_key")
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
                if base_url
                    .get(..7)
                    .is_some_and(|scheme| scheme.eq_ignore_ascii_case("http://"))
                {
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
        let base_url = sdk::providerhttp::validate_base_url(if base_url.is_empty() {
            "https://uc.qiniuapi.com"
        } else {
            base_url
        })?;
        let buckets_url = format!("{base_url}/buckets");
        let (signing_host, target) = buckets_url
            .split_once("://")
            .and_then(|(_, remainder)| remainder.split_once('/'))
            .ok_or_else(|| ValidationError::new("invalid Qiniu endpoint"))?;
        let signing_host = signing_host.to_owned();
        let signing_target = format!("/{target}");
        Ok(Self {
            credentials,
            http,
            buckets_url,
            signing_host,
            signing_target,
            max_response_bytes: if max_response_bytes == 0 {
                262144
            } else {
                max_response_bytes
            },
        })
    }
    /// Bind the read-only bucket list operation.
    pub fn list_buckets(self: &Arc<Self>) -> ListBucketsOperation {
        ListBucketsOperation::with_clock(self.clone(), std::time::SystemTime::now)
    }
}
