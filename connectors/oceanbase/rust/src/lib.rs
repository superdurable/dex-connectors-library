// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! List one page of instances in the selected OceanBase Cloud project.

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
    /// Provider credential from the access_key_id field.
    pub access_key_id: SecretString,
    /// Provider credential from the access_key_secret field.
    pub access_key_secret: SecretString,
    /// Provider credential from the project_id field.
    pub project_id: SecretString,
}

/// A validated OceanBase API binding, shared by its operations. Construction performs no network I/O.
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
    /// Bind stored site settings and credentials to an injected provider HTTP transport.
    pub fn from_project_with_transport(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Arc<dyn sdk::providerhttp::ProviderHttpTransport>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Self::bind_project(project, connection_name, Some(transport))
    }
    fn bind_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
        transport: Option<Arc<dyn sdk::providerhttp::ProviderHttpTransport>>,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("oceanbase", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("OceanBase connection is missing")?;
        if entry.provider != "oceanbase" {
            return Err("OceanBase project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(10);
        let mut limit = 1048576;
        let mut base_url = String::from("https://api-cloud-cn.oceanbase.com");
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "site" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "site" => {
                    base_url = match value.as_str() {
                        Some("international") => "https://api-cloud.oceanbase.com",
                        Some("domestic") => "https://api-cloud-cn.oceanbase.com",
                        _ => return Err("invalid OceanBase site".into()),
                    }
                    .to_owned();
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid OceanBase timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid OceanBase response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown OceanBase setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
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
                    access_key_id: credential("access_key_id")?,
                    access_key_secret: credential("access_key_secret")?,
                    project_id: credential("project_id")?,
                })
            }),
            None,
        )?;
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, timeout)?,
            None => ProviderHttpClient::new(timeout, AddressPolicy::PublicHttps)?,
        };
        Ok(Self::with_http_client(
            Arc::new(provider),
            http,
            limit,
            &base_url,
        )?)
    }
    /// Bind credentials and transport to the domestic or international OceanBase HTTPS origin.
    /// The response limit must be between one byte and 16 MiB.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        if !matches!(
            base_url,
            "https://api-cloud.oceanbase.com" | "https://api-cloud-cn.oceanbase.com"
        ) {
            return Err(ValidationError::new("invalid OceanBase site origin"));
        }
        if max_response_bytes == 0 || max_response_bytes > 16 << 20 {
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
    /// List one page of instances in the selected OceanBase Cloud project.
    pub fn list_instances(self: &Arc<Self>) -> ListInstancesOperation {
        ListInstancesOperation::with_request_sources(
            self.clone(),
            std::time::SystemTime::now,
            || {
                let mut bytes = [0; 16];
                getrandom::fill(&mut bytes).ok().map(|()| bytes)
            },
        )
    }
}
