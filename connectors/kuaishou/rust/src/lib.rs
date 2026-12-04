// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Kuaishou authorized video metadata in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod video_page;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// App ID and user access token resolved together for each provider call.
#[derive(Clone)]
pub struct Credentials {
    /// App ID assigned by Kuaishou.
    pub app_id: String,
    /// OAuth access token granted by the user.
    pub access_token: SecretString,
}

/// A validated Kuaishou API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    max_response_bytes: usize,
    page_size: usize,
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
        let key = sdk::projectconfig::ConnectionKey::new("kuaishou", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Kuaishou connection is missing")?;
        if entry.provider != "kuaishou" {
            return Err("Kuaishou project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(15);
        let mut limit = 262144;
        let mut page_size = 20;
        let mut base_url = String::from("https://open.kuaishou.com");
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" | "pageSize"
                    if value.as_str() == Some("") => {}
                "baseUrl" => {
                    base_url = value
                        .as_str()
                        .ok_or("invalid Kuaishou base URL")?
                        .to_owned();
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid Kuaishou timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Kuaishou response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                "pageSize" => {
                    let size = value
                        .as_u64()
                        .filter(|n| *n <= 200)
                        .ok_or("invalid Kuaishou page size")?;
                    if size > 0 {
                        page_size = size as usize;
                    }
                }
                _ => return Err("unknown Kuaishou setting".into()),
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
                        .get("appID")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("missing App ID")?
                        .to_owned(),
                    access_token: SecretString::new(
                        fields
                            .get("accessToken")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing access token")?,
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
            page_size,
        )?)
    }
    /// Bind a private credential source and a bounded HTTP transport. The response limit is in bytes.
    pub fn with_http_client(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
        page_size: usize,
    ) -> Result<Self, ValidationError> {
        if !(1..=200).contains(&page_size) {
            return Err(ValidationError::new(
                "Kuaishou page size must be between 1 and 200",
            ));
        }
        if max_response_bytes == 0 {
            return Err(ValidationError::new("invalid response size limit"));
        }
        let origin = sdk::providerhttp::validate_base_url(base_url)?
            .trim_end_matches('/')
            .to_owned();
        if origin
            .split_once("://")
            .is_none_or(|(_, authority)| authority.contains(['/', '?', '#']))
        {
            return Err(ValidationError::new("Kuaishou requires a base origin"));
        }
        Ok(Self {
            credentials,
            http,
            base_url: origin,
            page_size,
            max_response_bytes,
        })
    }
    /// Bind the read-only authorized video metadata operation.
    pub fn list_user_videos(self: &Arc<Self>) -> ListUserVideosOperation {
        ListUserVideosOperation::new(self.clone())
    }
}
