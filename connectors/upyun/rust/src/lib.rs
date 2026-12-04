// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Upyun storage usage in Dex Flows.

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
    /// Operator name field from the named connection.
    pub operator: String,
    /// Secret password field from the named connection.
    pub password: SecretString,
}

/// A validated Upyun API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    usage_url: url::Url,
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
        let key = sdk::projectconfig::ConnectionKey::new("upyun", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Upyun connection is missing")?;
        if entry.provider != "upyun" {
            return Err("Upyun project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(15);
        let mut limit = 1024;
        let mut base_url = String::new();
        let mut bucket = String::new();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => base_url = value.as_str().ok_or("invalid UPYUN endpoint")?.to_owned(),
                "bucket" => bucket = value.as_str().ok_or("invalid UPYUN bucket")?.to_owned(),
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid Upyun timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Upyun response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown Upyun setting".into()),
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
                    operator: fields
                        .get("operator")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("missing operator")?
                        .to_owned(),
                    password: SecretString::new(
                        fields
                            .get("password")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing credential field")?,
                    ),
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
            &bucket,
        )?)
    }
    /// Bind a private credential source and a bounded HTTP transport. The response limit is in bytes.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
        bucket: &str,
    ) -> Result<Self, ValidationError> {
        if !(5..=20).contains(&bucket.len())
            || !bucket.as_bytes()[0].is_ascii_lowercase()
            || !bucket
                .bytes()
                .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == b'-')
        {
            return Err(ValidationError::new("invalid UPYUN bucket"));
        }
        let base_url = sdk::providerhttp::validate_base_url(if base_url.is_empty() {
            "https://v0.api.upyun.com"
        } else {
            base_url
        })?;
        let usage_url = url::Url::parse(&format!("{base_url}/{bucket}/?usage"))
            .map_err(|_| ValidationError::new("invalid UPYUN usage URL"))?;
        Ok(Self {
            credentials,
            http,
            usage_url,
            max_response_bytes: if max_response_bytes == 0 {
                1024
            } else {
                max_response_bytes
            },
        })
    }
    /// Bind the read-only storage usage operation.
    pub fn get_service_usage(self: &Arc<Self>) -> GetServiceUsageOperation {
        GetServiceUsageOperation::with_clock(self.clone(), std::time::SystemTime::now)
    }
}
