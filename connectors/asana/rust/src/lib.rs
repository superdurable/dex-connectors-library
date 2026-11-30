// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Asana task operations and project change Triggers for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod add_comment;
mod create_task;
mod models;
mod task_events;
mod task_trigger;
mod task_write;
#[rustfmt::skip]
mod generated_trigger_bindings;
pub use add_comment::{AddCommentOperation, new_add_comment_step};
pub use create_task::{CreateTaskOperation, new_create_task_step};
pub use generated_trigger_bindings::{TaskChangedTrigger, define_task_changed_trigger_binding};
pub use task_events::{
    EventParentReference, TaskChangeAction, TaskChangedEvent, TaskChangedTriggerConfiguration,
};
pub use task_trigger::{
    ProjectTaskChangedRoute, ProjectTaskTriggerRunner, new_project_task_changed_trigger,
    new_project_task_trigger_runner, new_task_changed_trigger,
};
mod operations;
mod provider_fields;
mod task;
mod update_task;
pub use update_task::{UpdateTaskOperation, new_update_task_step};

pub use models::*;
pub use operations::*;

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// REST endpoint and maximum response size used by Asana task operations.
pub struct Config {
    /// Asana REST endpoint including the API version path.
    pub endpoint: String,
    /// Maximum bytes in a successful response. Defaults to 4194304 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            endpoint: "https://app.asana.com/api/1.0".into(),
            max_response_bytes: 4194304,
        }
    }
}
/// A validated Asana API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<SecretString>>,
    http: ProviderHttpClient,
    poll_quota: task_trigger::PollQuota,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and per-call account credentials.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        Self::from_project_with_interval(project, connection_name).map(|(client, _)| client)
    }

    fn from_project_with_interval(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<(Self, Duration), Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("asana", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Asana connection is missing")?;
        if entry.provider != "asana" {
            return Err("Asana project connection provider differs".into());
        }
        let mut config = Config::default();
        let mut poll_interval = task_trigger::DEFAULT_POLL_INTERVAL;
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "endpoint" if value.as_str() == Some("") => {}
                "endpoint" => {
                    config.endpoint = value
                        .as_str()
                        .ok_or("Invalid Asana API endpoint")?
                        .to_owned()
                }
                "pollInterval" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "pollInterval" => {
                    let nanos = value.as_i64().ok_or("invalid Asana poll interval")?;
                    if nanos != 0 && nanos < 5_000_000_000 {
                        return Err("Asana poll interval is below five seconds".into());
                    }
                    if nanos > 0 {
                        poll_interval = Duration::from_nanos(nanos as u64);
                    }
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Asana response size setting")?
                }
                _ => return Err("unknown Asana setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid credential fields".into());
                }
                Ok(SecretString::new(
                    fields
                        .get("access_token")
                        .and_then(serde_json::Value::as_str)
                        .ok_or("Missing Asana personal access token")?,
                ))
            }),
            None,
        )?;
        Ok((Self::new(config, Arc::new(provider))?, poll_interval))
    }

    /// Construct a client with a redirect-safe transport and call-time credentials.
    pub fn new(
        mut config: Config,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        if config.endpoint.is_empty() {
            config.endpoint = defaults.endpoint;
        }
        let policy = if config.endpoint.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(Duration::from_secs(20), policy)?;
        Self::with_http_client(
            &config.endpoint,
            config.max_response_bytes,
            credentials,
            http,
        )
    }
    /// Supply the transport used for Asana requests.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<SecretString>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Asana response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
            poll_quota: Default::default(),
        })
    }

    /// Create a task and recover its saved ID across Step attempts.
    pub fn create_task(self: &Arc<Self>) -> CreateTaskOperation {
        CreateTaskOperation(self.clone())
    }
    /// Add a plain-text task comment and recover the saved story across Step attempts.
    pub fn add_comment(self: &Arc<Self>) -> AddCommentOperation {
        AddCommentOperation(self.clone())
    }
    /// Set task fields or move a task to a section through a repeatable Mutation.
    pub fn update_task(self: &Arc<Self>) -> UpdateTaskOperation {
        UpdateTaskOperation(self.clone())
    }
    /// Read a task with its notes, workspace and custom fields.
    pub fn get_task(self: &Arc<Self>) -> GetTaskOperation {
        GetTaskOperation(self.clone())
    }
    /// Read one page of tasks in a project or section.
    pub fn list_tasks(self: &Arc<Self>) -> ListTasksOperation {
        ListTasksOperation(self.clone())
    }
}
