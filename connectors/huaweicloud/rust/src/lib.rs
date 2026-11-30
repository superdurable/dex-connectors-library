// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read HuaweiCloud accessible IAM projects in Dex Flows.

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

/// Private provider credentials resolved for each query attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Name of the IAM user’s owning account.
    pub account_name: SecretString,
    /// IAM account username.
    pub iam_username: SecretString,
    /// Password held by the IAM user.
    pub iam_password: SecretString,
}

/// A validated HuaweiCloud API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("huaweicloud", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("HuaweiCloud connection is missing")?;
        if entry.provider != "huaweicloud" {
            return Err("HuaweiCloud project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(10);
        let mut limit = 1048576;
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid HuaweiCloud timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid HuaweiCloud response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown HuaweiCloud setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
                    return Err("invalid credential fields".into());
                }
                Ok(Credentials {
                    account_name: SecretString::new(
                        fields
                            .get("account_name")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing credential field")?,
                    ),
                    iam_username: SecretString::new(
                        fields
                            .get("iam_username")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing credential field")?,
                    ),
                    iam_password: SecretString::new(
                        fields
                            .get("iam_password")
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
        Ok(Self::with_http_client(Arc::new(provider), http, limit)?)
    }
    /// Bind a private credential source and a bounded HTTP transport. The response limit is in bytes.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        if max_response_bytes == 0 || max_response_bytes > (16 << 20) {
            return Err(ValidationError::new("invalid response size limit"));
        }
        Ok(Self {
            credentials,
            http,
            max_response_bytes,
        })
    }
    /// Bind the read-only accessible IAM projects operation.
    pub fn list_accessible_projects(self: &Arc<Self>) -> ListAccessibleProjectsOperation {
        ListAccessibleProjectsOperation::new(self.clone())
    }
}
