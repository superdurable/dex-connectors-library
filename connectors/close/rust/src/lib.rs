// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Close CRM record queries, creations, draft sends, updates and deletions for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;

mod creation_fields;
mod limited_writes;
pub use limited_writes::*;
mod replacements;
mod writes;
pub use writes::*;
mod models;
mod operations;
mod provider_fields;
mod responses;
pub use models::*;
pub use operations::*;

use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpRequest, ProviderHttpResponse,
};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// The private API key resolved for each attempt of the named connection.
pub type Credentials = SecretString;

/// Endpoint, per-request timeout and maximum body size used by Close requests.
pub struct Config {
    /// Close API root for the workspace. HTTP is supported only for loopback tests.
    pub base_url: String,
    /// Maximum duration per API request. Defaults to 30 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 4 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.close.com/api/v1".into(),
            timeout: Duration::from_secs(30),
            max_response_bytes: 4 << 20,
        }
    }
}
/// A validated Close API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call private key.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("close", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Close connection is missing")?;
        if entry.provider != "close" {
            return Err("Close project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Close API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Close timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Close response size setting")?
                }
                _ => return Err("unknown Close setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Close credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Close private API key".into())
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
    pub fn new(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.base_url.is_empty() {
            config.base_url = defaults.base_url;
        }
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let policy = if config
            .base_url
            .get(..7)
            .is_some_and(|scheme| scheme.eq_ignore_ascii_case("http://"))
        {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_http_client(
            &config.base_url,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for Close requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?
            .trim_end_matches('/')
            .to_owned();
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Close response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
        })
    }

    /// List one page of leads.
    pub fn list_leads(self: &Arc<Self>) -> ListLeadsOperation {
        ListLeadsOperation(self.clone())
    }
    /// Read one Close lead by ID.
    pub fn get_lead(self: &Arc<Self>) -> GetLeadOperation {
        GetLeadOperation(self.clone())
    }
    /// List one page of contacts.
    pub fn list_contacts(self: &Arc<Self>) -> ListContactsOperation {
        ListContactsOperation(self.clone())
    }
    /// Read one Close contact by ID.
    pub fn get_contact(self: &Arc<Self>) -> GetContactOperation {
        GetContactOperation(self.clone())
    }
    /// List one page of opportunities.
    pub fn list_opportunities(self: &Arc<Self>) -> ListOpportunitiesOperation {
        ListOpportunitiesOperation(self.clone())
    }
    /// Read one Close opportunity by ID.
    pub fn get_opportunity(self: &Arc<Self>) -> GetOpportunityOperation {
        GetOpportunityOperation(self.clone())
    }
    /// List one page of tasks.
    pub fn list_tasks(self: &Arc<Self>) -> ListTasksOperation {
        ListTasksOperation(self.clone())
    }
    /// Read one Close task by ID.
    pub fn get_task(self: &Arc<Self>) -> GetTaskOperation {
        GetTaskOperation(self.clone())
    }
    /// List one page of notes.
    pub fn list_notes(self: &Arc<Self>) -> ListNotesOperation {
        ListNotesOperation(self.clone())
    }
    /// Read one Close note by ID.
    pub fn get_note(self: &Arc<Self>) -> GetNoteOperation {
        GetNoteOperation(self.clone())
    }
    /// List one page of call activities.
    pub fn list_calls(self: &Arc<Self>) -> ListCallsOperation {
        ListCallsOperation(self.clone())
    }
    /// Read one Close call activity by ID.
    pub fn get_call(self: &Arc<Self>) -> GetCallOperation {
        GetCallOperation(self.clone())
    }
    /// List one page of email activities.
    pub fn list_emails(self: &Arc<Self>) -> ListEmailsOperation {
        ListEmailsOperation(self.clone())
    }
    /// Read one Close email activity by ID.
    pub fn get_email(self: &Arc<Self>) -> GetEmailOperation {
        GetEmailOperation(self.clone())
    }
    /// List one page of SMS activities.
    pub fn list_sms(self: &Arc<Self>) -> ListSMSOperation {
        ListSMSOperation(self.clone())
    }
    /// Read one Close SMS activity by ID.
    pub fn get_sms(self: &Arc<Self>) -> GetSMSOperation {
        GetSMSOperation(self.clone())
    }
    /// List one page of meeting activities.
    pub fn list_meetings(self: &Arc<Self>) -> ListMeetingsOperation {
        ListMeetingsOperation(self.clone())
    }
    /// Read one Close meeting activity by ID.
    pub fn get_meeting(self: &Arc<Self>) -> GetMeetingOperation {
        GetMeetingOperation(self.clone())
    }
    fn send(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        body: Option<Vec<u8>>,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let key = self.resolve_key(call)?;
        let request = self.request(method, path, &key, body);
        self.http
            .send_traced(&request)
            .map_err(|_| FailureKind::Transport)
    }
    fn resolve_key(&self, call: &Call<'_>) -> Result<SecretString, FailureKind> {
        let key = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        if !providerhttp::is_header_safe_credential(key.reveal()) {
            return Err(FailureKind::Authentication);
        }
        Ok(key)
    }
    fn request(
        &self,
        method: &str,
        path: &str,
        key: &SecretString,
        body: Option<Vec<u8>>,
    ) -> ProviderHttpRequest {
        let request = ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
            .header("Accept", "application/json")
            .header(
                "Authorization",
                format!("Basic {}", STANDARD.encode(format!("{}:", key.reveal()))),
            );
        match body {
            Some(body) => request
                .header("Content-Type", "application/json")
                .body(body),
            None => request,
        }
    }
}
