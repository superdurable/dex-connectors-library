// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read records from a selected Airtable base and table through Dex Steps.
#[rustfmt::skip]
mod generated_definitions;
mod update_records;
mod upsert_records;
pub use update_records::*;
pub use upsert_records::*;
mod create_record;
mod delete_record;
pub use create_record::*;
pub use delete_record::*;
mod get_record;
mod list_records;
mod provider_fields;
mod record_change_cursor;
mod record_change_fetcher;
mod record_exchange;
mod record_trigger;
#[rustfmt::skip]
mod generated_trigger_bindings;
use dex_connectors_sdk as sdk;
pub use generated_trigger_bindings::{RecordChangedTrigger, define_record_changed_trigger_binding};
pub use get_record::*;
pub use list_records::*;
pub use record_change_fetcher::{RecordChangedEvent, RecordChangedTriggerConfiguration};
pub use record_trigger::{
    ProjectRecordChangedRoute, ProjectRecordChangedTriggerRunner,
    new_project_record_changed_trigger, new_project_record_changed_trigger_runner,
    new_record_changed_trigger,
};
use sdk::providerhttp::{self, AddressPolicy, ProviderHttpClient, ProviderHttpTransport};
use sdk::{CredentialProvider, SecretString, ValidationError};
use std::{sync::Arc, time::Duration};

/// Private account credentials resolved once per operation attempt.
#[derive(Clone)]
pub struct Credentials {
    /// Personal access token authorized for the selected base.
    pub personal_access_token: SecretString,
}

/// Airtable API endpoint and response size limit.
pub struct Config {
    /// API base URL. An empty value selects the public Airtable API.
    pub endpoint: String,
    /// Maximum bytes in a successful response. Defaults to 4194304 bytes.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            endpoint: "https://api.airtable.com".into(),
            max_response_bytes: 4194304,
        }
    }
}
/// A validated Airtable API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    poll_interval: Duration,
    poll_page_size: usize,
    poll_quota: record_trigger::PollQuota,
    next_request: std::sync::Mutex<std::collections::HashMap<String, std::time::Instant>>,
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
        let key = sdk::projectconfig::ConnectionKey::new("airtable", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Airtable connection is missing")?;
        if entry.provider != "airtable" {
            return Err("Airtable project connection provider differs".into());
        }
        let mut config = Config::default();
        let mut interval = Duration::from_secs(30);
        let mut page_size = 100;
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "endpoint" => {
                    config.endpoint = value.as_str().ok_or("invalid Airtable endpoint")?.into()
                }
                "pollInterval"
                    if value.as_u64().is_some_and(|n| {
                        n == 0 || (1_000_000_000..=i64::MAX as u64).contains(&n)
                    }) =>
                {
                    if let Some(ns) = value.as_u64().filter(|n| *n > 0) {
                        interval = Duration::from_nanos(ns);
                    }
                }
                "pollPageSize" if value.as_u64().is_some_and(|n| n <= 100) => {
                    if let Some(size) = value.as_u64().filter(|n| *n > 0) {
                        page_size = size as usize;
                    }
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Airtable response size setting")?
                }
                _ => return Err("unknown Airtable setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Airtable credential fields".into());
                }
                Ok(Credentials {
                    personal_access_token: SecretString::new(
                        fields
                            .get("personal_access_token")
                            .and_then(serde_json::Value::as_str)
                            .ok_or("Missing Airtable access token")?,
                    ),
                })
            }),
            None,
        )?;
        Ok(Self {
            poll_interval: interval,
            poll_page_size: page_size,
            ..Self::bind(config, Arc::new(provider), transport)?
        })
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
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let origin = if config.endpoint.is_empty() {
            defaults.endpoint
        } else {
            config.endpoint
        };
        let policy = if origin.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = match transport {
            Some(t) => ProviderHttpClient::with_transport(t, Duration::from_secs(25))?,
            None => ProviderHttpClient::new(Duration::from_secs(25), policy)?,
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
                "Airtable response limit must be positive",
            ));
        }
        Ok(Self {
            endpoint: origin.trim_end_matches('/').into(),
            max_response_bytes,
            credentials,
            http,
            poll_interval: Duration::from_secs(30),
            poll_page_size: 100,
            poll_quota: Default::default(),
            next_request: Default::default(),
        })
    }
    /// Append one record with bounded retries.
    pub fn create_record(self: &Arc<Self>) -> CreateRecordOperation {
        CreateRecordOperation(self.clone())
    }
    /// Merge records using stable field values.
    pub fn upsert_records(self: &Arc<Self>) -> UpsertRecordsOperation {
        UpsertRecordsOperation(self.clone())
    }
    /// Update named fields on one to ten records of one table.
    pub fn update_records(self: &Arc<Self>) -> UpdateRecordsOperation {
        UpdateRecordsOperation(self.clone())
    }
    /// Delete a record using its stable identifier.
    pub fn delete_record(self: &Arc<Self>) -> DeleteRecordOperation {
        DeleteRecordOperation(self.clone())
    }
    /// Read one filtered page from a table.
    pub fn list_records(self: &Arc<Self>) -> ListRecordsOperation {
        ListRecordsOperation(self.clone())
    }
    /// Read one record from the selected base.
    pub fn get_record(self: &Arc<Self>) -> GetRecordOperation {
        GetRecordOperation(self.clone())
    }
}
