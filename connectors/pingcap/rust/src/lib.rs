// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! List one page of projects visible to the TiDB Cloud key.

#[rustfmt::skip]
mod generated_definitions;
mod digest;
mod models;
mod operations;
mod page;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Credentials resolved together on each Dex attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Provider credential from the public_key field.
    pub public_key: SecretString,
    /// Provider credential from the private_key field.
    pub private_key: SecretString,
}

/// A validated PingCAP API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("pingcap", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("PingCAP connection is missing")?;
        if entry.provider != "pingcap" {
            return Err("PingCAP project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(10);
        let mut limit = 262144;
        let mut base_url = String::from("https://api.tidbcloud.com");
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    base_url = value.as_str().ok_or("invalid PingCAP base URL")?.to_owned();
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid PingCAP timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid PingCAP response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown PingCAP setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 2 {
                    return Err("invalid credential fields".into());
                }
                let credential = |k: &str| {
                    fields
                        .get(k)
                        .and_then(serde_json::Value::as_str)
                        .map(SecretString::new)
                        .ok_or("missing credential")
                };
                Ok(Credentials {
                    public_key: credential("public_key")?,
                    private_key: credential("private_key")?,
                })
            }),
            None,
        )?;
        let address_policy = if base_url.to_ascii_lowercase().starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(timeout, address_policy)?;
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
        Ok(Self {
            credentials,
            http,
            base_url: origin,
            max_response_bytes,
        })
    }
    /// List one page of projects visible to the TiDB Cloud key.
    pub fn list_projects(self: &Arc<Self>) -> ListProjectsOperation {
        ListProjectsOperation::with_request_sources(
            self.clone(),
            std::time::SystemTime::now,
            || {
                let mut bytes = [0; 16];
                getrandom::fill(&mut bytes).ok().map(|()| bytes)
            },
        )
    }
}
