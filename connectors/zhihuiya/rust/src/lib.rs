// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Zhihuiya patent valuation in Dex Flows.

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

/// A validated Zhihuiya API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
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
        let key = sdk::projectconfig::ConnectionKey::new("zhihuiya", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Zhihuiya connection is missing")?;
        if entry.provider != "zhihuiya" {
            return Err("Zhihuiya project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(10);
        let mut limit = 262144;
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid Zhihuiya timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Zhihuiya response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown Zhihuiya setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("invalid credential fields".into());
                }
                Ok(SecretString::new(
                    fields
                        .get("apiKey")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("missing API key")?,
                ))
            }),
            None,
        )?;
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, timeout)?,
            None => ProviderHttpClient::new(timeout, AddressPolicy::PublicHttps)?,
        };
        Ok(Self::with_http_client(Arc::new(provider), http, limit)?)
    }
    /// Bind a private credential source and a bounded HTTP transport. The response limit is in bytes, up to 16 MiB.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if !(1..=16 * 1024 * 1024).contains(&max_response_bytes) {
            return Err(ValidationError::new("invalid response size limit"));
        }
        Ok(Self {
            credentials,
            http,
            max_response_bytes,
        })
    }
    /// Bind the read-only valuation operation.
    pub fn get_patent_valuation(self: &Arc<Self>) -> GetPatentValuationOperation {
        GetPatentValuationOperation(self.clone())
    }
}
