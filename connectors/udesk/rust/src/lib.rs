// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read Udesk ticket status list in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod models;
mod operations;
mod ticket_status_response;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private provider credentials resolved for each query attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Administrator email used to sign the Udesk request.
    pub admin_email: SecretString,
    /// Private Udesk API token used for the signature.
    pub api_token: SecretString,
}

/// A validated Udesk API binding, shared by its operations. Construction performs no network I/O.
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
        let key = sdk::projectconfig::ConnectionKey::new("udesk", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Udesk connection is missing")?;
        if entry.provider != "udesk" {
            return Err("Udesk project connection provider differs".into());
        }
        let mut origin = String::new();
        let mut timeout = Duration::from_secs(10);
        let mut limit = 262144;
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" | "baseUrl" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    origin = account_origin(value.as_str().ok_or("invalid Udesk account origin")?)?;
                }
                "timeout" => {
                    let nanos = value
                        .as_i64()
                        .filter(|n| *n >= 0)
                        .ok_or("invalid Udesk timeout setting")?
                        as u64;
                    if nanos > 0 {
                        timeout = Duration::from_nanos(nanos);
                    }
                }
                "maxResponseBytes" => {
                    let size = value
                        .as_i64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Udesk response size setting")?;
                    if size > 0 {
                        limit = size;
                    }
                }
                _ => return Err("unknown Udesk setting".into()),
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
                    admin_email: SecretString::new(
                        fields
                            .get("admin_email")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing credential field")?,
                    ),
                    api_token: SecretString::new(
                        fields
                            .get("api_token")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("missing credential field")?,
                    ),
                })
            }),
            None,
        )?;
        let policy = if is_loopback_origin(&origin) {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, timeout)?,
            None => ProviderHttpClient::new(timeout, policy)?,
        };
        Self::with_http_client(&origin, Arc::new(provider), http, limit).map_err(Into::into)
    }
    /// Bind a Udesk account origin, per-call credentials, HTTP transport and positive response limit in bytes.
    pub fn with_http_client(
        origin: &str,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
    ) -> Result<Self, ValidationError> {
        let origin = account_origin(origin)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new("invalid response size limit"));
        }
        Ok(Self {
            origin,
            credentials,
            http,
            max_response_bytes,
        })
    }
    /// Bind the read-only ticket status list operation.
    pub fn list_ticket_statuses(self: &Arc<Self>) -> ListTicketStatusesOperation {
        ListTicketStatusesOperation::new(self.clone())
    }
}

fn account_origin(value: &str) -> Result<String, ValidationError> {
    let origin = sdk::providerhttp::validate_base_url(value)?.to_ascii_lowercase();
    let (scheme, authority) = origin.split_once("://").expect("validated URL has scheme");
    if is_loopback_origin(&origin) {
        return Ok(origin);
    }
    let account = authority.strip_suffix(".udesk.cn").unwrap_or("");
    if scheme != "https"
        || account.is_empty()
        || account.len() > 63
        || account.starts_with('-')
        || account.ends_with('-')
        || !account
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b == b'-')
    {
        return Err(ValidationError::new(
            "Udesk requires an HTTPS account subdomain or loopback origin",
        ));
    }
    Ok(origin)
}
fn is_loopback_origin(origin: &str) -> bool {
    let Some((_, authority)) = origin.split_once("://") else {
        return false;
    };
    ["127.0.0.1", "localhost", "[::1]"].iter().any(|host| {
        authority == *host
            || authority
                .strip_prefix(host)
                .and_then(|suffix| suffix.strip_prefix(':'))
                .is_some_and(|port| port.parse::<u16>().is_ok_and(|n| n > 0))
    })
}

#[cfg(test)]
mod tests {
    use super::account_origin;

    #[test]
    fn validates_account_origins_before_network_access() {
        for origin in [
            "",
            "http://example.udesk.cn",
            "https://udesk.cn",
            "https://bad.example",
            "https://a.b.udesk.cn",
            "https://-a.udesk.cn",
            "https://a-.udesk.cn",
            "https://a.udesk.cn:443",
            "https://a.udesk.cn/path",
            "https://user@a.udesk.cn",
            "https://a.udesk.cn?x",
            "https://a.udesk.cn#x",
            "http://127.0.0.2",
        ] {
            assert!(account_origin(origin).is_err(), "{origin}");
        }
        for origin in [
            "https://example.udesk.cn",
            "https://Tenant-1.udesk.cn/",
            "http://127.0.0.1:8080",
            "http://[::1]:8080",
            "https://localhost:8000",
        ] {
            assert!(account_origin(origin).is_ok(), "{origin}");
        }
    }
}
