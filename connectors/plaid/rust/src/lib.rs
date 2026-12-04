// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read account and Item metadata and disconnect Plaid Items in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod item_response;
mod models;
mod operations;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Secret values resolved together for one Plaid Item.
#[derive(Clone)]
pub struct Credentials {
    /// Plaid client identifier sent in the client ID header.
    pub client_id: SecretString,
    /// Environment-specific Plaid API secret sent in the secret header.
    pub secret: SecretString,
    /// Linked Item token sent in the JSON request body.
    pub access_token: SecretString,
}

/// A validated Plaid API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("plaid", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Plaid connection is missing")?;
        if entry.provider != "plaid" {
            return Err("Plaid project connection provider differs".into());
        }
        let mut timeout = Duration::from_secs(15);
        let mut limit = 1048576;
        let mut base_url = String::from("https://sandbox.plaid.com");
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    base_url = value.as_str().ok_or("invalid Plaid base URL")?.to_owned();
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid Plaid timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Plaid response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown Plaid setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 3 {
                    return Err("invalid credential fields".into());
                }
                let secret = |name: &str| {
                    fields
                        .get(name)
                        .and_then(serde_json::Value::as_str)
                        .map(SecretString::new)
                        .ok_or("missing Plaid credential")
                };
                Ok(Credentials {
                    client_id: secret("client_id")?,
                    secret: secret("secret")?,
                    access_token: secret("access_token")?,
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
    /// Read the account IDs, types and subtypes for the linked Item.
    pub fn get_accounts(self: &Arc<Self>) -> GetAccountsOperation {
        GetAccountsOperation(self.clone())
    }
    /// Read the identity and products for the linked Item.
    pub fn get_item(self: &Arc<Self>) -> GetItemOperation {
        GetItemOperation(self.clone())
    }
    /// Disconnect the linked Item and invalidate its access token.
    pub fn remove_item(self: &Arc<Self>) -> RemoveItemOperation {
        RemoveItemOperation(self.clone())
    }
}
