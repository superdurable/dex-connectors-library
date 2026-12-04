// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Create, read, list, update, close, reopen, and delete Todoist tasks in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod task_status;
pub use task_status::*;
mod create_task;
pub use create_task::*;
mod delete_task;
pub use delete_task::*;
mod update_task;
pub use update_task::*;
mod models;
mod operations;
mod provider_fields;

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpResponse, ProviderHttpTransport,
};
use sdk::{Call, CredentialProvider, FailureKind, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private account credentials resolved once per operation attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Personal API token for the selected Todoist account.
    pub api_token: SecretString,
}

/// Per-request timeout and maximum body size used by Todoist operations.
pub struct Config {
    /// API base URL. An empty value selects the public Todoist API.
    pub base_url: String,
    /// Maximum duration per API request. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1048576 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.todoist.com/api/v1".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 1048576,
        }
    }
}
/// A validated Todoist API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    base_url: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call account credentials.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Self::bind_project(project, connection_name, None)
    }
    /// Bind project settings and per-call credentials with an injected HTTP transport.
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
        let key = sdk::projectconfig::ConnectionKey::new("todoist", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Todoist connection is missing")?;
        if entry.provider != "todoist" {
            return Err("Todoist project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Todoist origin")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Todoist timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Todoist response size setting")?
                }
                _ => return Err("unknown Todoist setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Todoist credential fields".into());
                }
                Ok(Credentials {
                    api_token: SecretString::new(
                        fields
                            .get("api_token")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Todoist access token")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self::bind(config, Arc::new(provider), transport)?)
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        Self::bind(config, credentials, None)
    }
    fn bind(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        transport: Option<Arc<dyn ProviderHttpTransport>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let origin = if config.base_url.is_empty() {
            defaults.base_url
        } else {
            config.base_url
        };
        let policy = if origin.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, config.timeout)?,
            None => ProviderHttpClient::new(config.timeout, policy)?,
        };
        Self::with_http_client(&origin, config.max_response_bytes, credentials, http)
    }
    /// Bind a transport, a validated API base URL, and a positive response size limit in bytes.
    pub fn with_http_client(
        origin: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let origin = providerhttp::validate_base_url(origin)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Todoist response limit must be positive",
            ));
        }
        Ok(Self {
            base_url: origin.trim_end_matches('/').into(),
            max_response_bytes,
            credentials,
            http,
        })
    }
    /// Read one task by its immutable ID.
    pub fn get_task(self: &Arc<Self>) -> GetTaskOperation {
        GetTaskOperation(self.clone())
    }
    /// Read one page of task summaries.
    pub fn list_tasks(self: &Arc<Self>) -> ListTasksOperation {
        ListTasksOperation(self.clone())
    }
    /// Delete a task and its subtasks by immutable ID.
    pub fn delete_task(self: &Arc<Self>) -> DeleteTaskOperation {
        DeleteTaskOperation(self.clone())
    }
    /// Replace specified task fields and confirm ambiguous successful replies by reading the task.
    pub fn update_task_content(self: &Arc<Self>) -> UpdateTaskContentOperation {
        UpdateTaskContentOperation(self.clone())
    }
    /// Close a task with a command UUID preserved across retries.
    pub fn close_task(self: &Arc<Self>) -> CloseTaskOperation {
        CloseTaskOperation(self.clone())
    }
    /// Restore a completed task to active status.
    pub fn reopen_task(self: &Arc<Self>) -> ReopenTaskOperation {
        ReopenTaskOperation(self.clone())
    }
    /// Create a task with a stable request ID and bounded resend after an unknown outcome.
    pub fn create_task(self: &Arc<Self>) -> CreateTaskOperation {
        CreateTaskOperation(self.clone())
    }
    fn send(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
    ) -> Result<(ProviderHttpResponse, SecretString), FailureKind> {
        let deadline = std::time::Instant::now() + Duration::from_secs(25);
        let credentials = self.resolve_credentials(call)?;
        let response = self.send_with_credentials(method, path, None, &credentials, deadline)?;
        Ok((response, credentials.api_token))
    }
    fn resolve_credentials(&self, call: &Call<'_>) -> Result<Credentials, FailureKind> {
        let credentials = self.credentials.resolve(call).map_err(|error| {
            use sdk::projectconfig::ProjectConfigError;
            if sdk::is_reauthorization_required(error.as_ref())
                || matches!(
                    error.downcast_ref::<ProjectConfigError>(),
                    Some(
                        ProjectConfigError::ObjectNotFound
                            | ProjectConfigError::ConnectionNotSelected
                            | ProjectConfigError::BrokerRejected(_)
                    )
                )
            {
                FailureKind::Authentication
            } else {
                FailureKind::Availability
            }
        })?;
        let token = credentials.api_token.reveal();
        if token.is_empty() || !providerhttp::is_header_safe_credential(token) {
            return Err(FailureKind::Authentication);
        }
        Ok(credentials)
    }
    fn send_with_credentials(
        &self,
        method: &str,
        path: &str,
        body: Option<(&str, Vec<u8>)>,
        credentials: &Credentials,
        deadline: std::time::Instant,
    ) -> Result<ProviderHttpResponse, FailureKind> {
        let token = credentials.api_token.reveal();
        if deadline.saturating_duration_since(std::time::Instant::now()) < Duration::from_secs(3) {
            return Err(FailureKind::Availability);
        }
        let request = self.task_request(method, path, token);
        let request = match body {
            Some((content_type, body)) => request.header("Content-Type", content_type).body(body),
            None => request,
        };
        self.http
            .send_traced_before(&request, deadline)
            .map_err(|_| FailureKind::Transport)
    }
    fn task_request(
        &self,
        method: &str,
        path: &str,
        token: &str,
    ) -> providerhttp::ProviderHttpRequest {
        providerhttp::ProviderHttpRequest::new(method, format!("{}{path}", self.base_url))
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {token}"))
    }
}

fn encode_task_fields(fields: &impl serde::Serialize) -> Option<Vec<u8>> {
    // Go's encoder escapes HTML-sensitive and JavaScript line-separator characters before enforcing the byte limit.
    let wire = serde_json::to_string(fields)
        .ok()?
        .replace('&', "\\u0026")
        .replace('<', "\\u003c")
        .replace('>', "\\u003e")
        .replace('\u{2028}', "\\u2028")
        .replace('\u{2029}', "\\u2029");
    (wire.len() <= 1 << 20).then(|| wire.into_bytes())
}
